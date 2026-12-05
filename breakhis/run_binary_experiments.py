#!/usr/bin/env python3
"""
Kịch bản Huấn luyện Nhiều Mô hình Phân loại Nhị phân (Binary Classification)
kết hợp Thử nghiệm các Chiến lược Đóng băng Trọng số (Weight Freezing Strategies).

Các mô hình hỗ trợ:
  1. resnet50         - CNN kinh điển với Residual Connections
  2. efficientnet_b3  - CNN hiện đại với Compound Scaling & MBConv
  3. swin_tiny        - Vision Transformer (Shifted Windows)
  4. densenet121      - CNN với Dense Connections chuyên dụng trong y tế

Các kịch bản đóng băng trọng số:
  - 'frozen'   : Đóng băng 100% Backbone (Linear Probing / Feature Extraction).
                 Chỉ train Head phân loại mới. Tốc độ cực nhanh, kiểm tra khả năng
                 tổng quát hóa của đặc trưng ImageNet trên ảnh mô bệnh học.
  - 'warmup'   : Đóng băng 3 epoch đầu (Head Warmup), sau đó rã đông toàn bộ
                 với learning rate vi sai (backbone 0.1x lr, head 1x lr).
  - 'unfrozen' : Mở khóa toàn bộ mô hình ngay từ Epoch 0 (End-to-End Fine-Tuning).

Sử dụng:
  # Chạy thử kiểm tra cấu hình (dry-run):
  python run_binary_experiments.py --dry-run

  # Chạy 1 mô hình cụ thể với kịch bản đóng băng:
  python run_binary_experiments.py --backbones resnet50 --scenarios frozen

  # Chạy so sánh kịch bản đóng băng trên ResNet-50 và EfficientNet-B3:
  python run_binary_experiments.py --backbones resnet50 efficientnet_b3 --scenarios frozen warmup unfrozen
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Sequence

PROJECT_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(PROJECT_ROOT))

# Danh sách mô hình và kịch bản mặc định
AVAILABLE_BACKBONES = [
    "resnet50",
    "densenet121",
    "efficientnet_b3",
    "convnext_tiny",
    "convnextv2_tiny",
    "swin_tiny",
    "deit3_small",
    "eva02_tiny",
    "maxvit_tiny",
    "caformer_s18",
    "fastvit_s12",
    "mobilenetv4_medium",
]
AVAILABLE_SCENARIOS = ["frozen", "warmup", "unfrozen"]


def detect_data_root() -> Path:
    """Tự động tìm kiếm thư mục dữ liệu BreaKHis_v1."""
    candidates = [
        PROJECT_ROOT / "data/BreaKHis_v1",
        PROJECT_ROOT / "data/BreaKHis_v1/BreaKHis_v1",
        PROJECT_ROOT / "data/BreaKHis_v1/histology_slides/breast",
        Path("/content/breakhis/data/BreaKHis_v1"),
        Path("/content/breakhis/data/BreaKHis_v1/BreaKHis_v1"),
    ]
    for c in candidates:
        if c.is_dir() and ((c / "benign").is_dir() or (c / "histology_slides").is_dir()):
            return c
    # Fallback mặc định
    return PROJECT_ROOT / "data/BreaKHis_v1"


def build_experiment_spec(
    backbone: str,
    scenario: str,
    epochs: int,
    batch_size: int,
    lr: float,
    drive_dir: str | None = None,
) -> dict:
    """Tạo thông số chi tiết cho từng thí nghiệm."""
    name = f"{backbone}_binary_{scenario}"
    out_dir = PROJECT_ROOT / f"models/{name}"

    args = [
        sys.executable, "-m", "src.train",
        "--backbone", backbone,
        "--task", "binary",
        "--epochs", str(epochs),
        "--batch-size", str(batch_size),
        "--lr", str(lr),
        "--out", str(out_dir),
    ]

    if drive_dir:
        sync_target = Path(drive_dir) / name
        args.extend(["--sync-dir", str(sync_target)])

    if scenario == "frozen":
        args.append("--freeze-backbone")
        desc = "Đóng băng 100% Backbone (Chỉ huấn luyện Classification Head)"
    elif scenario == "warmup":
        freeze_ep = min(3, max(1, epochs // 5))
        args.extend(["--freeze-epochs", str(freeze_ep)])
        desc = f"Warmup Head: Đóng băng {freeze_ep} epoch đầu, sau đó rã đông toàn bộ"
    elif scenario == "unfrozen":
        desc = "Mở khóa toàn bộ (End-to-End Fine-Tuning từ Epoch 0)"
    else:
        raise ValueError(f"Kịch bản không hợp lệ: {scenario}")

    return {
        "name": name,
        "backbone": backbone,
        "scenario": scenario,
        "out_dir": out_dir,
        "desc": desc,
        "cmd_args": args,
    }


def run_experiment(exp: dict, data_root: Path, dry_run: bool = False) -> dict:
    """Thực thi một thí nghiệm huấn luyện."""
    cmd = exp["cmd_args"] + ["--data-root", str(data_root)]

    print("\n" + "=" * 76)
    print(f"🚀 THÍ NGHIỆM: {exp['name'].upper()}")
    print(f"   - Mô hình     : {exp['backbone']}")
    print(f"   - Kịch bản    : {exp['scenario'].upper()} ({exp['desc']})")
    print(f"   - Thư mục lưu : {exp['out_dir']}")
    print(f"   - Lệnh gọi    : {' '.join(cmd)}")
    print("=" * 76)

    if dry_run:
        print("[DRY-RUN] Bỏ qua thực thi thực tế.")
        return {"status": "SKIPPED_DRY_RUN"}

    t0 = time.time()
    result = subprocess.run(cmd, cwd=str(PROJECT_ROOT))
    duration = time.time() - t0

    if result.returncode != 0:
        print(f"❌ Thất bại với mã lỗi {result.returncode} sau {duration / 60:.1f} phút.")
        return {"status": "FAILED", "code": result.returncode, "duration_min": duration / 60}

    print(f"✅ Hoàn thành thí nghiệm {exp['name']} trong {duration / 60:.1f} phút!")
    
    summary_path = exp["out_dir"] / "summary.json"
    summary_data = {}
    if summary_path.is_file():
        try:
            with open(summary_path) as f:
                summary_data = json.load(f)
        except Exception:
            pass

    return {
        "status": "SUCCESS",
        "duration_min": duration / 60,
        "summary": summary_data,
    }


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Chạy bộ thí nghiệm huấn luyện Binary với các kịch bản đóng băng trọng số.")
    parser.add_argument(
        "--backbones", nargs="+", choices=AVAILABLE_BACKBONES, default=["resnet50", "efficientnet_b3"],
        help="Danh sách các backbone cần huấn luyện.",
    )
    parser.add_argument(
        "--scenarios", nargs="+", choices=AVAILABLE_SCENARIOS, default=["frozen", "warmup", "unfrozen"],
        help="Các kịch bản đóng băng trọng số cần thử nghiệm.",
    )
    parser.add_argument("--epochs", type=int, default=25, help="Số lượng epoch cho mỗi thí nghiệm (mặc định: 25).")
    parser.add_argument("--batch-size", type=int, default=32, help="Kích thước batch (mặc định: 32).")
    parser.add_argument("--lr", type=float, default=3e-4, help="Learning rate (mặc định: 3e-4).")
    parser.add_argument("--data-root", type=str, default=None, help="Đường dẫn thư mục dữ liệu BreaKHis_v1.")
    parser.add_argument("--drive-dir", type=str, default=None,
                        help="Thư mục Google Drive để tự động đồng bộ checkpoint liên tục (ví dụ: /content/drive/MyDrive/breakhis_models).")
    parser.add_argument("--dry-run", action="store_true", help="Chỉ in ra danh sách thí nghiệm mà không chạy.")

    args = parser.parse_args(argv)

    data_root = Path(args.data_root) if args.data_root else detect_data_root()
    print(f"🔍 Đường dẫn dữ liệu được sử dụng: {data_root}")
    if args.drive_dir:
        print(f"💾 Tự động đồng bộ Google Drive: {args.drive_dir}")

    # Sinh danh sách các kịch bản thí nghiệm
    experiments = []
    for b in args.backbones:
        for s in args.scenarios:
            experiments.append(build_experiment_spec(
                b, s, args.epochs, args.batch_size, args.lr, drive_dir=args.drive_dir
            ))

    print(f"\n📋 Tổng số thí nghiệm được lên lịch: {len(experiments)}")
    for i, exp in enumerate(experiments, 1):
        print(f"  {i}. [{exp['backbone']}] kịch bản [{exp['scenario']}]: {exp['desc']}")

    # Thực thi tuần tự
    results = {}
    for exp in experiments:
        res = run_experiment(exp, data_root, dry_run=args.dry_run)
        results[exp["name"]] = res

    # Tổng kết
    print("\n" + "=" * 76)
    print("📊 BẢNG TỔNG KẾT BỘ THÍ NGHIỆM")
    print("=" * 76)
    for name, res in results.items():
        st = res.get("status")
        dur = res.get("duration_min", 0.0)
        summary = res.get("summary", {})
        pat_acc = summary.get("test_pat_acc")
        test_loss = summary.get("test_loss")
        acc_str = f"Test Pat Acc: {pat_acc * 100:.1f}%" if pat_acc is not None else ""
        loss_str = f"Test Loss: {test_loss:.3f}" if test_loss is not None else ""
        print(f"  * {name:<32} -> Trạng thái: {st:<10} | {acc_str:<22} | {loss_str:<18} | Thời gian: {dur:.1f}m")


if __name__ == "__main__":
    main()
