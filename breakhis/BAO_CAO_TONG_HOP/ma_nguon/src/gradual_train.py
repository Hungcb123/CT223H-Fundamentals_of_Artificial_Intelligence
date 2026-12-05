"""Gradual Unfreezing Training Loop for BreakHis classifiers.

Chiến lược: Mở khóa dần dần từ lớp cuối lên lớp đầu (Gradual Unfreezing)
thay vì đóng băng toàn bộ rồi mở khóa hết như cách warmup cũ.

Usage::

    python -m src.gradual_train \
        --data-root data/BreaKHis_v1 \
        --backbone convnext_tiny \
        --task binary \
        --epochs 20 \
        --unfreeze-every 4 \
        --out models/convnext_tiny_gradual

Lịch trình mở khóa (Unfreezing Schedule) cho 20 epoch, unfreeze-every=4:
    Epoch  0-3:  Chỉ train Head (100% backbone frozen)
    Epoch  4-7:  Mở Stage cuối cùng (stage 3 / blocks cuối)
    Epoch  8-11: Mở Stage kế cuối (stage 2 / blocks giữa)
    Epoch 12-15: Mở Stage kế tiếp (stage 1 / blocks đầu)
    Epoch 16-19: Mở toàn bộ (stage 0 + stem/patch_embed)

Key differences vs train.py:
* train.py: freeze N epochs → unfreeze ALL → single differential LR (0.1x)
* gradual_train.py: unfreeze 1 stage at a time → each new stage gets 0.1x LR
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import time
from collections import defaultdict
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Sequence

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, WeightedRandomSampler

from . import dataset as ds_mod
from .dataset import (
    BreakHisDataset, VALID_MAGNIFICATIONS,
    patient_level_split, scan_directory, split_summary, to_dataframe,
)
from .models import SPECS, build_model, BreakHisClassifier
from .stain_norm import MacenkoNormalizer
from .transforms import eval_transform, train_transform
from .unfreezing import complete_backbone_stages, keep_frozen_modules_in_eval


# ---------------------------------------------------------------------------

@dataclass
class GradualTrainConfig:
    data_root: str
    out_dir: str
    backbone: str = "convnext_tiny"
    task: str = "binary"
    magnifications: tuple[int, ...] = VALID_MAGNIFICATIONS
    epochs: int = 20
    batch_size: int = 32
    lr: float = 1.5e-4
    weight_decay: float = 1e-3
    dropout: float = 0.25
    val_size: float = 0.15
    test_size: float = 0.15
    seed: int = 42
    num_workers: int = 2
    use_stain_norm: bool = True
    stain_ref: str | None = None
    use_amp: bool = True
    early_stop_patience: int = 20  # cao hơn vì gradual unfreezing cần thời gian
    grad_clip: float = 1.0
    sync_dir: str | None = None
    unfreeze_every: int = 4  # Mở khóa 1 stage mỗi N epoch
    complete_schedule: bool = False  # Opt-in; preserve historical experiments


# ---------------------------------------------------------------------------
# KIẾN TRÚC CỦA TỪNG BACKBONE - PHÂN CHIA STAGE ĐỂ ĐÓNG BĂNG THEO LỚP
# ---------------------------------------------------------------------------

def _get_backbone_stages(model: BreakHisClassifier, backbone: str) -> list[dict]:
    """Trả về danh sách các stage/group từ LỚP ĐẦU đến LỚP CUỐI.
    
    Mỗi phần tử là dict:
        {"name": tên stage, "params": list các parameters, "description": mô tả}
    
    Thứ tự: từ nông → sâu (stage đầu tiên là stem/patch_embed, cuối cùng là stage sâu nhất).
    Khi gradual unfreeze, ta mở từ CUỐI (sâu nhất) lên ĐẦU (nông nhất).
    """
    body = model.backbone
    stages = []
    
    if backbone in ("convnext_tiny", "convnextv2_tiny"):
        # ConvNeXt: stem → stages[0] → stages[1] → stages[2] → stages[3]
        # Tổng: 4 stages + stem = 5 groups
        stages.append({
            "name": "Stem (4x4 Conv Patchify)",
            "params": list(body.stem.parameters()),
            "description": "Tầng nhúng ảnh đầu vào bằng Conv 4x4 stride 4",
        })
        for i, stage in enumerate(body.stages):
            depth_desc = ["nông (edge/texture)", "trung bình thấp", "trung bình sâu (hình dạng)", "sâu nhất (ngữ nghĩa cấp cao)"]
            stages.append({
                "name": f"Stage {i} ({sum(p.numel() for p in stage.parameters()):,} params)",
                "params": list(stage.parameters()),
                "description": f"Tầng đặc trưng {depth_desc[i]}",
            })
    
    elif backbone == "caformer_s18":
        # CAFormer: stem → stages[0](Conv) → stages[1](Conv) → stages[2](Attention) → stages[3](Attention)
        stages.append({
            "name": "Stem (Conv Embedding)",
            "params": list(body.stem.parameters()),
            "description": "Tầng nhúng ảnh đầu vào bằng Conv",
        })
        stage_types = ["Conv (MHCA cục bộ)", "Conv (MHCA cục bộ)", "Transformer (Self-Attention toàn cục)", "Transformer (Self-Attention toàn cục)"]
        for i, stage in enumerate(body.stages):
            stages.append({
                "name": f"Stage {i} - {stage_types[i]} ({sum(p.numel() for p in stage.parameters()):,} params)",
                "params": list(stage.parameters()),
                "description": f"Tầng {stage_types[i]}",
            })
    
    elif backbone == "mobilenetv4_medium":
        # MobileNetV4: conv_stem+bn1 → blocks[0] → blocks[1] → blocks[2] → blocks[3] → blocks[4] → conv_head+norm_head
        stem_params = list(body.conv_stem.parameters()) + list(body.bn1.parameters())
        stages.append({
            "name": "Stem (Conv 3x3)",
            "params": stem_params,
            "description": "Tầng Conv đầu tiên",
        })
        for i, block in enumerate(body.blocks):
            block_desc = ["UIB nông", "UIB trung bình thấp", "UIB trung bình (ExtraDW)", "UIB sâu (ExtraDW + ConvNext)", "UIB đầu ra"]
            stages.append({
                "name": f"Block {i} ({sum(p.numel() for p in block.parameters()):,} params)",
                "params": list(block.parameters()),
                "description": f"Khối {block_desc[i]}",
            })
        head_params = list(body.conv_head.parameters()) + list(body.norm_head.parameters())
        stages.append({
            "name": "Conv Head (1x1 Expansion)",
            "params": head_params,
            "description": "Tầng mở rộng kênh trước pooling",
        })
    
    elif backbone == "eva02_tiny":
        # EVA02: patch_embed → blocks[0-2] → blocks[3-5] → blocks[6-8] → blocks[9-11] → fc_norm
        stages.append({
            "name": "Patch Embedding (Conv 14x14)",
            "params": list(body.patch_embed.parameters()),
            "description": "Tầng chia ảnh thành patches 14x14",
        })
        # Nhóm 12 blocks thành 4 groups (3 blocks / group) để khớp lịch 4-epoch
        block_list = list(body.blocks)
        group_names = ["Blocks 0-2 (nông)", "Blocks 3-5 (trung bình thấp)", "Blocks 6-8 (trung bình sâu)", "Blocks 9-11 (sâu nhất)"]
        for gi, gname in enumerate(group_names):
            group_params = []
            for bi in range(gi * 3, (gi + 1) * 3):
                group_params.extend(block_list[bi].parameters())
            stages.append({
                "name": f"{gname} ({sum(p.numel() for p in group_params):,} params)",
                "params": list(group_params),
                "description": f"Nhóm Transformer {gname}",
            })
        # fc_norm 
        if hasattr(body, 'fc_norm') and sum(p.numel() for p in body.fc_norm.parameters()) > 0:
            stages.append({
                "name": "FC Norm",
                "params": list(body.fc_norm.parameters()),
                "description": "Layer Norm trước classifier",
            })
    
    else:
        # Fallback: coi toàn bộ backbone là 1 stage duy nhất
        stages.append({
            "name": f"Full Backbone ({backbone})",
            "params": list(body.parameters()),
            "description": "Toàn bộ backbone (không phân chia stage)",
        })
    
    return stages


def _freeze_all_backbone(model: BreakHisClassifier):
    """Đóng băng toàn bộ backbone, chỉ để Head huấn luyện."""
    for p in model.backbone.parameters():
        p.requires_grad = False


def _unfreeze_stages(stages: list[dict], stage_indices: list[int]):
    """Mở khóa các stage theo chỉ số (từ cuối lên đầu)."""
    for idx in stage_indices:
        if 0 <= idx < len(stages):
            for p in stages[idx]["params"]:
                p.requires_grad = True


def _build_optimizer_groups(model: BreakHisClassifier, stages: list[dict], 
                           unfrozen_stage_indices: list[int], base_lr: float,
                           weight_decay: float) -> torch.optim.Optimizer:
    """Xây dựng optimizer với LR vi sai theo độ sâu stage.
    
    Stage mới mở khóa (sâu nhất, gần Head nhất) → LR cao hơn
    Stage cũ đã mở từ trước (nông hơn) → LR thấp hơn
    Head → LR cao nhất (base_lr)
    """
    param_groups = []
    
    # Head luôn được train với LR cao nhất
    param_groups.append({
        "params": list(model.head.parameters()),
        "lr": base_lr,
        "name": "Head (Linear Classifier)",
    })
    
    # Dropout (nếu có params, thường không có)
    if hasattr(model, 'dropout'):
        dp_params = [p for p in model.dropout.parameters() if p.requires_grad]
        if dp_params:
            param_groups.append({"params": dp_params, "lr": base_lr, "name": "Dropout"})
    
    # Các stage backbone: stage mở khóa muộn nhất (sâu nhất) → LR = base_lr * 0.1
    # Stage mở khóa trước đó → LR giảm dần
    if unfrozen_stage_indices:
        # Sắp xếp từ sâu → nông (cuối → đầu)
        sorted_indices = sorted(unfrozen_stage_indices, reverse=True)
        for rank, stage_idx in enumerate(sorted_indices):
            stage = stages[stage_idx]
            trainable_params = [p for p in stage["params"] if p.requires_grad]
            if trainable_params:
                # Stage mới mở (rank=0) → 0.1x, stage cũ (rank=1) → 0.01x, ...
                lr_scale = 0.1 ** (rank + 1)
                lr_scale = max(lr_scale, 1e-3)  # Sàn tối thiểu 0.001x
                stage_lr = base_lr * lr_scale
                param_groups.append({
                    "params": trainable_params,
                    "lr": stage_lr,
                    "name": stage["name"],
                })
    
    return torch.optim.AdamW(param_groups, weight_decay=weight_decay)


# ---------------------------------------------------------------------------
# Data loading (tái sử dụng chính xác logic từ train.py)
# ---------------------------------------------------------------------------

def _load_or_build_splits(cfg: GradualTrainConfig) -> dict[str, pd.DataFrame]:
    out_dir = Path(cfg.out_dir)
    cache = out_dir / f"splits_seed{cfg.seed}.parquet"
    if cache.exists():
        print(f"[gradual_train] Tải lại phân chia dữ liệu từ cache: {cache}")
        all_df = pd.read_parquet(cache)
        return {
            name: all_df[all_df["__split__"] == name].drop(columns="__split__")
                       .reset_index(drop=True)
            for name in ("train", "val", "test")
        }

    print(f"[gradual_train] scanning {cfg.data_root} for BreakHis images …")
    records = scan_directory(cfg.data_root)
    if not records:
        raise FileNotFoundError(
            f"No BreakHis-formatted .png files found under {cfg.data_root}. "
            "Did you point --data-root at the BreaKHis_v1/ directory?"
        )
    df = to_dataframe(records)
    print(f"[gradual_train] parsed {len(df):,} images / {df['patient_id'].nunique()} patients")

    splits = patient_level_split(
        df,
        val_size=cfg.val_size,
        test_size=cfg.test_size,
        random_state=cfg.seed,
        stratify_on=cfg.task,
    )
    print(split_summary(splits).to_string(index=False))

    cache.parent.mkdir(parents=True, exist_ok=True)
    pd.concat([sub.assign(__split__=name) for name, sub in splits.items()]) \
        .to_parquet(cache, index=False)
    return splits


def _collate(batch):
    imgs = torch.stack([b[0] for b in batch], dim=0)
    labels = torch.tensor([b[1] for b in batch], dtype=torch.long)
    metas = [b[2] for b in batch]
    return imgs, labels, metas


def _make_loaders(cfg, splits, spec, stain_normalizer):
    t_train = train_transform(spec.input_size, spec.mean, spec.std)
    t_eval  = eval_transform(spec.input_size, spec.mean, spec.std)

    train_ds = BreakHisDataset(splits["train"], task=cfg.task,
                               magnifications=cfg.magnifications,
                               transform=t_train,
                               stain_normalizer=stain_normalizer,
                               return_meta=True)
    val_ds   = BreakHisDataset(splits["val"],   task=cfg.task,
                               magnifications=cfg.magnifications,
                               transform=t_eval,
                               stain_normalizer=stain_normalizer,
                               return_meta=True)
    test_ds  = BreakHisDataset(splits["test"],  task=cfg.task,
                               magnifications=cfg.magnifications,
                               transform=t_eval,
                               stain_normalizer=stain_normalizer,
                               return_meta=True)

    counts = train_ds.class_counts().astype(np.float64)
    counts[counts == 0] = 1
    class_weights = 1.0 / counts
    sample_weights = np.array(
        [class_weights[lbl] for lbl in train_ds.df[train_ds._label_col]],
        dtype=np.float64,
    )
    sampler = WeightedRandomSampler(
        weights=torch.tensor(sample_weights, dtype=torch.double),
        num_samples=len(sample_weights),
        replacement=True,
    )

    train_loader = DataLoader(train_ds, batch_size=cfg.batch_size,
                              sampler=sampler, num_workers=cfg.num_workers,
                              pin_memory=True, drop_last=True,
                              collate_fn=_collate)
    val_loader   = DataLoader(val_ds, batch_size=cfg.batch_size, shuffle=False,
                              num_workers=cfg.num_workers, pin_memory=True,
                              collate_fn=_collate)
    test_loader  = DataLoader(test_ds, batch_size=cfg.batch_size, shuffle=False,
                              num_workers=cfg.num_workers, pin_memory=True,
                              collate_fn=_collate)
    return train_loader, val_loader, test_loader, train_ds


# ---------------------------------------------------------------------------
# Training / eval epoch
# ---------------------------------------------------------------------------

def _patient_accuracy(probs: np.ndarray, labels: np.ndarray, metas: list[dict]) -> float:
    """Average probability per patient → predict argmax → compare to label."""
    bucket: dict[str, list[np.ndarray]] = defaultdict(list)
    label_for: dict[str, int] = {}
    for p, y, m in zip(probs, labels, metas):
        pid = m["patient_id"]
        bucket[pid].append(p)
        label_for[pid] = int(y)
    correct = 0
    for pid, ps in bucket.items():
        pred = int(np.mean(ps, axis=0).argmax())
        if pred == label_for[pid]:
            correct += 1
    return correct / max(1, len(bucket))


def _run_epoch(model, loader, *, optimizer=None, scaler=None, device, train=True, 
               grad_clip=1.0, freeze_module_state=False):
    model.train(mode=train)
    if train and freeze_module_state:
        keep_frozen_modules_in_eval(model)
    total_loss = 0.0
    total_n = 0
    all_probs: list[np.ndarray] = []
    all_labels: list[int] = []
    all_meta: list[dict] = []

    use_autocast = (scaler is not None) and (device.type == "cuda")
    if hasattr(torch, "amp") and hasattr(torch.amp, "autocast"):
        autocast_ctx = torch.amp.autocast("cuda", enabled=use_autocast)
    else:
        autocast_ctx = torch.cuda.amp.autocast(enabled=use_autocast)

    with torch.set_grad_enabled(train):
        for imgs, labels, metas in loader:
            imgs = imgs.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)

            if train:
                optimizer.zero_grad(set_to_none=True)

            with autocast_ctx:
                logits = model(imgs)
                loss = F.cross_entropy(logits, labels)

            if train:
                if scaler is not None:
                    scaler.scale(loss).backward()
                    if grad_clip > 0:
                        scaler.unscale_(optimizer)
                        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=grad_clip)
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    loss.backward()
                    if grad_clip > 0:
                        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=grad_clip)
                    optimizer.step()

            total_loss += loss.item() * imgs.size(0)
            total_n += imgs.size(0)
            probs = F.softmax(logits.detach().float(), dim=1).cpu().numpy()
            all_probs.append(probs)
            all_labels.extend(labels.cpu().tolist())
            all_meta.extend(metas)

    probs_np = np.concatenate(all_probs, axis=0) if all_probs else np.zeros((0, 1))
    labels_np = np.array(all_labels)
    img_acc = float((probs_np.argmax(1) == labels_np).mean()) if total_n else 0.0
    pat_acc = _patient_accuracy(probs_np, labels_np, all_meta) if total_n else 0.0
    return total_loss / max(1, total_n), img_acc, pat_acc


# ---------------------------------------------------------------------------
# Sync to Google Drive
# ---------------------------------------------------------------------------

def _sync_to_drive(out_dir: Path, sync_dir: str):
    if not sync_dir:
        return
    dst = Path(sync_dir)
    dst.mkdir(parents=True, exist_ok=True)
    filenames = ["best.pt", "last.pt", "history.csv", "training_curves.png",
                 "summary.json", "config.json", "unfreeze_schedule.json"]
    filenames.extend(p.name for p in out_dir.glob("splits_seed*.parquet"))
    for fname in filenames:
        src = out_dir / fname
        if src.exists():
            shutil.copy2(src, dst / fname)
    print(f"[gradual_train] 📁 Đã đồng bộ kết quả sang Drive: {dst}")


# ---------------------------------------------------------------------------
# Plot training curves
# ---------------------------------------------------------------------------

def _plot_curves(history: list[dict], out_dir: Path, schedule_log: list[dict]):
    try:
        import matplotlib.pyplot as plt
        import matplotlib.patches as mpatches
    except ImportError:
        print("[gradual_train] matplotlib not available, skip plotting")
        return

    epochs = [h["epoch"] for h in history]
    
    fig, axes = plt.subplots(1, 3, figsize=(20, 6))
    fig.suptitle("Gradual Unfreezing Training Curves", fontsize=14, fontweight="bold")

    # Tô nền từng phase
    colors_bg = ["#FFE0E0", "#E0FFE0", "#E0E0FF", "#FFFFE0", "#E0FFFF", "#FFE0FF"]
    for si, sched in enumerate(schedule_log):
        color = colors_bg[si % len(colors_bg)]
        for ax in axes:
            ax.axvspan(sched["start_epoch"] - 0.5, sched["end_epoch"] + 0.5, 
                      alpha=0.3, color=color, label=sched["label"] if ax == axes[0] else None)

    # 1. Loss
    axes[0].plot(epochs, [h["train_loss"] for h in history], "b-o", label="Train Loss", markersize=4)
    axes[0].plot(epochs, [h["val_loss"] for h in history], "r-s", label="Val Loss", markersize=4)
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].set_title("Hàm mất mát (Loss)")
    axes[0].legend(fontsize=8)
    axes[0].grid(True, alpha=0.3)

    # 2. Image Accuracy
    axes[1].plot(epochs, [h["train_img_acc"] for h in history], "b-o", label="Train Img Acc", markersize=4)
    axes[1].plot(epochs, [h["val_img_acc"] for h in history], "r-s", label="Val Img Acc", markersize=4)
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Accuracy")
    axes[1].set_title("Độ chính xác Ảnh (Image Accuracy)")
    axes[1].legend(fontsize=8)
    axes[1].grid(True, alpha=0.3)

    # 3. Patient Accuracy
    axes[2].plot(epochs, [h["train_pat_acc"] for h in history], "b-o", label="Train Pat Acc", markersize=4)
    axes[2].plot(epochs, [h["val_pat_acc"] for h in history], "r-s", label="Val Pat Acc", markersize=4)
    axes[2].set_xlabel("Epoch")
    axes[2].set_ylabel("Accuracy")
    axes[2].set_title("Độ chính xác Bệnh nhân (Patient Accuracy)")
    axes[2].legend(fontsize=8)
    axes[2].grid(True, alpha=0.3)

    # Legend cho các phase
    phase_patches = []
    for si, sched in enumerate(schedule_log):
        color = colors_bg[si % len(colors_bg)]
        phase_patches.append(mpatches.Patch(color=color, alpha=0.5, label=sched["label"]))
    fig.legend(handles=phase_patches, loc="lower center", ncol=min(3, len(phase_patches)), 
               fontsize=8, bbox_to_anchor=(0.5, -0.02))

    plt.tight_layout()
    plt.savefig(out_dir / "training_curves.png", dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[gradual_train] 📊 Đã lưu biểu đồ: {out_dir / 'training_curves.png'}")


# ---------------------------------------------------------------------------
# MAIN TRAINING FUNCTION
# ---------------------------------------------------------------------------

def train(cfg: GradualTrainConfig) -> dict:
    if cfg.complete_schedule and (cfg.unfreeze_every < 1 or cfg.epochs < 5 * cfg.unfreeze_every):
        raise ValueError("Complete schedule needs head warmup + four unfreezing phases")
    out_dir = Path(cfg.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(out_dir / "config.json", "w") as f:
        json.dump(asdict(cfg), f, indent=2, default=str)

    torch.manual_seed(cfg.seed)
    np.random.seed(cfg.seed)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    splits = _load_or_build_splits(cfg)

    stain_norm = None
    if cfg.use_stain_norm:
        if cfg.stain_ref:
            stain_norm = MacenkoNormalizer.from_image_path(cfg.stain_ref)
        else:
            stain_norm = MacenkoNormalizer()
            print("[gradual_train] Sử dụng Macenko normalizer mặc định")

    num_classes = 2 if cfg.task == "binary" else 8
    model, spec = build_model(cfg.backbone, num_classes,
                              pretrained=True, dropout=cfg.dropout)
    model = model.to(device)

    train_loader, val_loader, test_loader, train_ds = _make_loaders(cfg, splits, spec, stain_norm)

    # ===== LẤY CẤU TRÚC STAGE CỦA BACKBONE =====
    backbone_stages = (complete_backbone_stages(model, cfg.backbone)
                       if cfg.complete_schedule else _get_backbone_stages(model, cfg.backbone))
    num_stages = len(backbone_stages)
    
    print(f"\n{'='*70}")
    print(f"  GRADUAL UNFREEZING: {cfg.backbone.upper()}")
    print(f"  Tổng số stage backbone: {num_stages}")
    print(f"  Mở khóa 1 stage mỗi {cfg.unfreeze_every} epoch")
    print(f"{'='*70}")
    for i, s in enumerate(backbone_stages):
        print(f"  Stage {i}: {s['name']} — {s['description']}")
    print(f"{'='*70}\n")

    # ===== ĐÓNG BĂNG TOÀN BỘ BACKBONE =====
    _freeze_all_backbone(model)
    
    total_params = sum(p.numel() for p in model.parameters())
    trainable_params = sum(p.numel() for p in model.parameters() if p.requires_grad)
    print(f"[gradual_train] Khởi tạo: Backbone 100% FROZEN. "
          f"Trainable: {trainable_params:,} / {total_params:,} "
          f"({trainable_params / max(1, total_params) * 100:.2f}%)")

    # ===== LẬP LỊCH MỞ KHÓA =====
    # stage_indices: từ cuối (sâu nhất) → đầu (nông nhất)
    unfreeze_order = list(range(num_stages - 1, -1, -1))  # [N-1, N-2, ..., 1, 0]
    schedule_log = []
    
    # Phase 0: Head-only warmup
    schedule_log.append({
        "start_epoch": 0,
        "end_epoch": min(cfg.unfreeze_every - 1, cfg.epochs - 1),
        "label": f"Phase 0: Head-only warmup",
        "unfrozen_stages": [],
    })
    
    for phase_idx, stage_idx in enumerate(unfreeze_order):
        start_ep = (phase_idx + 1) * cfg.unfreeze_every
        if start_ep >= cfg.epochs:
            break
        end_ep = min((phase_idx + 2) * cfg.unfreeze_every - 1, cfg.epochs - 1)
        unfrozen_so_far = unfreeze_order[:phase_idx + 1]
        stage_name = backbone_stages[stage_idx]["name"]
        schedule_log.append({
            "start_epoch": start_ep,
            "end_epoch": end_ep,
            "label": f"Phase {phase_idx + 1}: Mở {stage_name}",
            "unfrozen_stages": list(unfrozen_so_far),
        })
    
    print("\n📋 LỊCH TRÌNH MỞ KHÓA (Unfreezing Schedule):")
    for s in schedule_log:
        print(f"  Epoch {s['start_epoch']:2d}-{s['end_epoch']:2d}: {s['label']}")
    print()

    # Lưu schedule
    with open(out_dir / "unfreeze_schedule.json", "w") as f:
        json.dump(schedule_log, f, indent=2, ensure_ascii=False)

    # ===== OPTIMIZER BAN ĐẦU: CHỈ HEAD =====
    unfrozen_stage_indices = []
    optimizer = _build_optimizer_groups(model, backbone_stages, unfrozen_stage_indices,
                                        cfg.lr, cfg.weight_decay)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=cfg.unfreeze_every)

    if cfg.use_amp and device.type == "cuda":
        try:
            scaler = torch.amp.GradScaler("cuda")
        except (AttributeError, TypeError):
            scaler = torch.cuda.amp.GradScaler()
    else:
        scaler = None

    best_pat_acc = -1.0
    best_val_loss = float("inf")
    best_path = out_dir / "best.pt"
    history = []
    patience = 0

    for epoch in range(cfg.epochs):
        # ===== KIỂM TRA CÓ CẦN MỞ KHÓA STAGE MỚI KHÔNG =====
        phase_idx = epoch // cfg.unfreeze_every  # 0, 1, 2, 3, 4
        
        if phase_idx > 0 and epoch % cfg.unfreeze_every == 0:
            # Mở khóa stage tiếp theo (từ cuối lên đầu)
            stages_to_open = phase_idx  # Số stage cần mở (không tính Head)
            new_unfreeze = unfreeze_order[:stages_to_open]
            
            if new_unfreeze != unfrozen_stage_indices:
                unfrozen_stage_indices = new_unfreeze
                latest_stage_idx = unfreeze_order[stages_to_open - 1]
                latest_stage = backbone_stages[latest_stage_idx]
                
                # Mở khóa các stage mới
                _unfreeze_stages(backbone_stages, unfrozen_stage_indices)
                
                trainable_now = sum(p.numel() for p in model.parameters() if p.requires_grad)
                print(f"\n{'🔓'*20}")
                print(f"  Epoch {epoch}: MỞ KHÓA {latest_stage['name']}")
                print(f"  Tổng stage đã mở: {len(unfrozen_stage_indices)}/{num_stages}")
                print(f"  Trainable params: {trainable_now:,} / {total_params:,} "
                      f"({trainable_now / max(1, total_params) * 100:.2f}%)")
                print(f"{'🔓'*20}\n")
                
                # Tái tạo optimizer với LR vi sai cho từng stage
                optimizer = _build_optimizer_groups(model, backbone_stages, unfrozen_stage_indices,
                                                    cfg.lr, cfg.weight_decay)
                remaining_epochs = cfg.epochs - epoch
                scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(
                    optimizer, T_max=min(cfg.unfreeze_every, remaining_epochs),
                )
                
                # In LR cho từng group
                for pg in optimizer.param_groups:
                    if "name" in pg:
                        print(f"  📌 {pg['name']}: LR = {pg['lr']:.2e}")

        t0 = time.time()
        tr_loss, tr_img, tr_pat = _run_epoch(
            model, train_loader, optimizer=optimizer, scaler=scaler,
            device=device, train=True, grad_clip=cfg.grad_clip,
            freeze_module_state=cfg.complete_schedule,
        )
        va_loss, va_img, va_pat = _run_epoch(
            model, val_loader, optimizer=None, scaler=None,
            device=device, train=False,
        )
        scheduler.step()
        dt = time.time() - t0

        current_lr = optimizer.param_groups[0]["lr"]
        row = dict(
            epoch=epoch, lr=current_lr,
            train_loss=tr_loss, train_img_acc=tr_img, train_pat_acc=tr_pat,
            val_loss=va_loss, val_img_acc=va_img, val_pat_acc=va_pat,
            secs=round(dt, 1),
            num_unfrozen_stages=len(unfrozen_stage_indices),
        )
        history.append(row)

        # Log
        phase_label = f"Phase {phase_idx}"
        print(
            f"[Ep {epoch:02d}] [{phase_label}] "
            f"Loss {tr_loss:.4f}/{va_loss:.4f} | "
            f"ImgAcc {tr_img:.4f}/{va_img:.4f} | "
            f"PatAcc {tr_pat:.4f}/{va_pat:.4f} | "
            f"LR {current_lr:.2e} | {dt:.1f}s"
        )

        # ===== LƯU CHECKPOINT TỐT NHẤT =====
        improved = False
        if va_pat > best_pat_acc or (va_pat == best_pat_acc and va_loss < best_val_loss):
            best_pat_acc = va_pat
            best_val_loss = va_loss
            torch.save(model.state_dict(), best_path)
            improved = True
            patience = 0
            print(f"  ✅ Kỷ lục mới! Val PatAcc={va_pat:.4f}, Val Loss={va_loss:.4f} → Lưu best.pt")
        else:
            patience += 1

        # Lưu last.pt
        torch.save(model.state_dict(), out_dir / "last.pt")

        # Lưu history CSV liên tục
        pd.DataFrame(history).to_csv(out_dir / "history.csv", index=False)

        # Sync to Drive
        _sync_to_drive(out_dir, cfg.sync_dir)

        # Early stopping
        if patience >= cfg.early_stop_patience:
            print(f"\n⚠️ Early Stopping: {cfg.early_stop_patience} epoch không cải thiện. Dừng tại epoch {epoch}.")
            break

    # ===== ĐÁNH GIÁ TRÊN TEST SET =====
    print(f"\n{'='*70}")
    print("  ĐÁNH GIÁ CUỐI CÙNG TRÊN TẬP TEST")
    print(f"{'='*70}")
    model.load_state_dict(torch.load(best_path, map_location=device, weights_only=True))
    te_loss, te_img, te_pat = _run_epoch(
        model, test_loader, optimizer=None, scaler=None,
        device=device, train=False,
    )
    print(f"  Test Loss: {te_loss:.4f}")
    print(f"  Test Image Accuracy: {te_img:.4f} ({te_img*100:.1f}%)")
    print(f"  Test Patient Accuracy: {te_pat:.4f} ({te_pat*100:.1f}%)")

    summary = {
        "best_val_pat_acc": best_pat_acc,
        "test_loss": te_loss,
        "test_img_acc": te_img,
        "test_pat_acc": te_pat,
        "epochs_run": len(history),
        "strategy": "gradual_unfreezing",
        "unfreeze_every": cfg.unfreeze_every,
        "schedule_version": "complete_v1" if cfg.complete_schedule else "legacy",
    }
    with open(out_dir / "summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    # Plot
    _plot_curves(history, out_dir, schedule_log)

    # Final sync
    _sync_to_drive(out_dir, cfg.sync_dir)

    return summary


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def parse_args() -> GradualTrainConfig:
    p = argparse.ArgumentParser(
        description="Gradual Unfreezing Training for BreakHis classifiers"
    )
    p.add_argument("--data-root", required=True)
    p.add_argument("--backbone", default="convnext_tiny")
    p.add_argument("--task", default="binary", choices=["binary", "subtype"])
    p.add_argument("--magnifications", nargs="+", type=int,
                    default=list(VALID_MAGNIFICATIONS))
    p.add_argument("--epochs", type=int, default=20)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--lr", type=float, default=1.5e-4)
    p.add_argument("--weight-decay", type=float, default=1e-3)
    p.add_argument("--dropout", type=float, default=0.25)
    p.add_argument("--num-workers", type=int, default=2)
    p.add_argument("--no-stain-norm", action="store_true")
    p.add_argument("--grad-clip", type=float, default=1.0)
    p.add_argument("--early-stop-patience", type=int, default=20)
    p.add_argument("--unfreeze-every", type=int, default=4,
                    help="Mở khóa 1 stage mỗi N epoch (mặc định: 4)")
    p.add_argument("--out", required=True)
    p.add_argument("--sync-dir", default=None)
    p.add_argument("--complete-schedule", action="store_true",
                   help="Four exhaustive groups; all backbone parameters open in phase 4")
    args = p.parse_args()

    return GradualTrainConfig(
        data_root=args.data_root,
        out_dir=args.out,
        backbone=args.backbone,
        task=args.task,
        magnifications=tuple(args.magnifications),
        epochs=args.epochs,
        batch_size=args.batch_size,
        lr=args.lr,
        weight_decay=args.weight_decay,
        dropout=args.dropout,
        num_workers=args.num_workers,
        use_stain_norm=not args.no_stain_norm,
        use_amp=True,
        early_stop_patience=args.early_stop_patience,
        grad_clip=args.grad_clip,
        sync_dir=args.sync_dir,
        unfreeze_every=args.unfreeze_every,
        complete_schedule=args.complete_schedule,
    )


if __name__ == "__main__":
    cfg = parse_args()
    train(cfg)
