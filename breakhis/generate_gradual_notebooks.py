#!/usr/bin/env python3
"""
Tạo 5 notebook Colab: giữ 4 lịch Gradual legacy và thêm ResNet-50 complete_v1.
Nhóm legacy:
1. ConvNeXt-Tiny:        CNN thế hệ mới (Meta AI CVPR 2022)
2. CAFormer-S18:         Lai Conv+Transformer SOTA (CVPR 2023)
3. MobileNetV4-Medium:   Mobile/Edge CNN (Google ECCV 2024)
4. EVA02-Tiny:           Pure ViT với SwiGLU (CVPR 2024)

Mỗi notebook chạy 1 kịch bản duy nhất: Gradual Unfreezing 20 epoch.
So sánh với kết quả Warmup cũ (đã chạy trước đó).
"""

import json
import shutil
from pathlib import Path

out_dir = Path(__file__).resolve().parent / "notebooks/gradual_unfreezing"
out_dir.mkdir(parents=True, exist_ok=True)

# ===========================================================================
# CẤU HÌNH 4 MODEL - GIỮ NGUYÊN THAM SỐ NHƯ LẦN CHẠY CŨ (trừ freeze logic)
# ===========================================================================

models_config = [
    {
        "filename": "gradual_convnext_tiny.ipynb",
        "model_name": "convnext_tiny",
        "title": "ConvNeXt-Tiny — Gradual Unfreezing (CNN thế hệ mới - Meta AI CVPR 2022)",
        "strategy_desc": (
            "### 🧊→🔥 Chiến lược Gradual Unfreezing cho ConvNeXt-Tiny\n",
            "\n",
            "**Cấu trúc backbone**: Stem → Stage 0 (237K) → Stage 1 (992K) → Stage 2 (11.1M) → Stage 3 (15.5M)\n",
            "\n",
            "**Lịch trình mở khóa 20 epoch**:\n",
            "| Epoch | Phase | Hành động | LR |\n",
            "|-------|-------|-----------|----|\n",
            "| 0-3   | Head Warmup | Chỉ train Linear Head, 100% backbone frozen | 1.5e-4 |\n",
            "| 4-7   | Mở Stage 3 | Mở lớp sâu nhất (15.5M params) | Head: 1.5e-4, Stage 3: 1.5e-5 |\n",
            "| 8-11  | Mở Stage 2 | Mở lớp trung bình sâu (11.1M params) | Head: 1.5e-4, Stage 3: 1.5e-5, Stage 2: 1.5e-6 |\n",
            "| 12-15 | Mở Stage 1 | Mở lớp trung bình thấp (992K params) | LR vi sai giảm dần |\n",
            "| 16-19 | Mở Stem+S0 | Mở toàn bộ còn lại | LR vi sai giảm dần |\n",
            "\n",
            "**So sánh vs Warmup cũ**: Warmup cũ freeze 2 epoch → unfreeze ALL cùng lúc. Gradual mở từng tầng.\n",
        ),
        "epochs": 20,
        "batch_size": 32,
        "lr": "1.5e-4",
        "weight_decay": "1e-3",
        "dropout": 0.25,
        "grad_clip": 1.0,
        "early_stop_patience": 20,
        "unfreeze_every": 4,
    },
    {
        "filename": "gradual_caformer_s18.ipynb",
        "model_name": "caformer_s18",
        "title": "CAFormer-S18 — Gradual Unfreezing (Kiến trúc Lai Conv+Transformer SOTA - CVPR 2023)",
        "strategy_desc": (
            "### 🧊→🔥 Chiến lược Gradual Unfreezing cho CAFormer-S18\n",
            "\n",
            "**Cấu trúc backbone**: Stem → Stage 0 (Conv, 167K) → Stage 1 (Conv, 702K) → Stage 2 (Attention, 11.4M) → Stage 3 (Attention, 10.9M)\n",
            "\n",
            "**Lịch trình mở khóa 20 epoch**:\n",
            "| Epoch | Phase | Hành động | Đặc điểm |\n",
            "|-------|-------|-----------|----------|\n",
            "| 0-3   | Head Warmup | Chỉ train Head | 100% backbone frozen |\n",
            "| 4-7   | Mở Stage 3 | Mở Transformer Attention cuối (10.9M) | Attention toàn cục, nhạy nhất |\n",
            "| 8-11  | Mở Stage 2 | Mở Transformer Attention giữa (11.4M) | Self-Attention lớn nhất |\n",
            "| 12-15 | Mở Stage 1 | Mở Conv cục bộ (702K) | MHCA cục bộ |\n",
            "| 16-19 | Mở Stem+S0 | Mở toàn bộ | Conv Embedding + Stage đầu |\n",
            "\n",
            "**Đặc biệt**: CAFormer kết hợp Conv (Stage 0-1) và Transformer (Stage 2-3). Gradual Unfreezing cho phép kiểm soát riêng từng loại.\n",
        ),
        "epochs": 20,
        "batch_size": 32,
        "lr": "1e-4",
        "weight_decay": "1e-2",
        "dropout": 0.3,
        "grad_clip": 1.0,
        "early_stop_patience": 20,
        "unfreeze_every": 4,
    },
    {
        "filename": "gradual_mobilenetv4_medium.ipynb",
        "model_name": "mobilenetv4_medium",
        "title": "MobileNetV4-Medium — Gradual Unfreezing (Google ECCV 2024 - Universal Inverted Bottleneck)",
        "strategy_desc": (
            "### 🧊→🔥 Chiến lược Gradual Unfreezing cho MobileNetV4-Medium\n",
            "\n",
            "**Cấu trúc backbone**: Stem → Block 0 (43K) → Block 1 (60K) → Block 2 (1.5M) → Block 3 (5.3M) → Block 4 (248K) → Conv Head (1.2M)\n",
            "\n",
            "**Lịch trình mở khóa 20 epoch**:\n",
            "| Epoch | Phase | Hành động | Mô tả |\n",
            "|-------|-------|-----------|-------|\n",
            "| 0-3   | Head Warmup | Chỉ train classifier Head | Frozen backbone |\n",
            "| 4-7   | Mở Conv Head | Mở 1x1 Expansion layer (1.2M) | Tầng mở rộng kênh |\n",
            "| 8-11  | Mở Block 4 | Mở UIB cuối (248K) | UIB đầu ra |\n",
            "| 12-15 | Mở Block 3 | Mở UIB sâu nhất (5.3M) | ExtraDW + ConvNext |\n",
            "| 16-19 | Mở Block 2+1+0+Stem | Mở toàn bộ còn lại | Stem + UIB nông |\n",
            "\n",
            "**Đặc biệt**: MobileNetV4 dùng Universal Inverted Bottleneck (UIB) linh hoạt.\n",
        ),
        "epochs": 20,
        "batch_size": 32,
        "lr": "2e-4",
        "weight_decay": "1e-3",
        "dropout": 0.2,
        "grad_clip": 1.0,
        "early_stop_patience": 20,
        "unfreeze_every": 4,
    },
    {
        "filename": "gradual_eva02_tiny.ipynb",
        "model_name": "eva02_tiny",
        "title": "EVA-02-Tiny — Gradual Unfreezing (Pure ViT tối tân với SwiGLU & Sub-LN - CVPR 2024)",
        "strategy_desc": (
            "### 🧊→🔥 Chiến lược Gradual Unfreezing cho EVA02-Tiny\n",
            "\n",
            "**Cấu trúc backbone**: Patch Embed (113K) → Blocks 0-2 (1.3M) → Blocks 3-5 (1.3M) → Blocks 6-8 (1.3M) → Blocks 9-11 (1.3M)\n",
            "\n",
            "**Lịch trình mở khóa 20 epoch** (12 blocks được nhóm thành 4 groups x 3 blocks):\n",
            "| Epoch | Phase | Hành động | Mô tả |\n",
            "|-------|-------|-----------|-------|\n",
            "| 0-3   | Head Warmup | Chỉ train classifier Head | 100% ViT frozen |\n",
            "| 4-7   | Mở Blocks 9-11 | Mở nhóm sâu nhất (3 blocks, 1.3M) | Attention ngữ nghĩa cấp cao |\n",
            "| 8-11  | Mở Blocks 6-8 | Mở nhóm trung bình sâu (1.3M) | Attention trung bình |\n",
            "| 12-15 | Mở Blocks 3-5 | Mở nhóm trung bình thấp (1.3M) | Attention nông hơn |\n",
            "| 16-19 | Mở Patch Embed + Blocks 0-2 | Mở toàn bộ (1.4M) | Patch embedding + blocks đầu |\n",
            "\n",
            "**Đặc biệt**: ViT thuần với SwiGLU activation + Rotary Position Embedding (RoPE). Rất nhạy với LR.\n",
        ),
        "epochs": 20,
        "batch_size": 32,
        "lr": "8e-5",
        "weight_decay": "2e-2",
        "dropout": 0.3,
        "grad_clip": 1.0,
        "early_stop_patience": 20,
        "unfreeze_every": 4,
    },
]


# ===========================================================================
# TẠO NOTEBOOK
# ===========================================================================

for cfg in models_config:
    strategy_lines = cfg["strategy_desc"] if isinstance(cfg["strategy_desc"], tuple) else (cfg["strategy_desc"],)
    
    nb = {
        "cells": [
            # ===== CELL 1: Markdown giới thiệu =====
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# 🧊→🔥 Gradual Unfreezing: {cfg['title']}\n",
                    f"> **Phân loại**: Nhị phân BreaKHis (Lành tính - Benign vs Ác tính - Malignant).\n",
                    f"> **Mục đích**: So sánh chiến lược đóng băng theo LỚP (Gradual Unfreezing) vs đóng băng theo EPOCH (Warmup cũ).\n",
                    "\n",
                    *strategy_lines,
                    "\n",
                    f"> **Đồng bộ tự động**: `best.pt`, `last.pt`, `history.csv`, `training_curves.png` sang Google Drive."
                ]
            },
            # ===== CELL 2: Mount Drive =====
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 1] Kết nối Google Drive để tự động lưu checkpoint an toàn\n",
                    "from google.colab import drive\n",
                    "import os\n",
                    "drive.mount('/content/drive')\n",
                    "\n",
                    f"DRIVE_BACKUP = '/content/drive/MyDrive/breakhis_backup/gradual_{cfg['model_name']}'\n",
                    "os.makedirs(DRIVE_BACKUP, exist_ok=True)\n",
                    "print(f'✅ Thư mục lưu checkpoint trên Drive: {DRIVE_BACKUP}')"
                ]
            },
            # ===== CELL 3: Install & unzip =====
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 2] Cài đặt thư viện & chuẩn bị mã nguồn\n",
                    "!pip install -q timm albumentations pandas scikit-learn matplotlib seaborn kagglehub\n",
                    "\n",
                    "import os\n",
                    "# Tự động tìm và giải nén payload code\n",
                    "if not os.path.exists('/content/breakhis/src'):\n",
                    "    zip_candidates = [\n",
                    "        '/content/colab_binary_payload.zip',\n",
                    "        '/content/drive/MyDrive/breakhis_backup/colab_binary_payload.zip',\n",
                    "        '/content/drive/MyDrive/colab_binary_payload.zip'\n",
                    "    ]\n",
                    "    found_zip = None\n",
                    "    for z in zip_candidates:\n",
                    "        if os.path.exists(z):\n",
                    "            found_zip = z\n",
                    "            break\n",
                    "    \n",
                    "    if found_zip:\n",
                    "        print(f'📦 Đang giải nén mã nguồn từ: {found_zip}')\n",
                    "        !unzip -q -o \"$found_zip\" -d /content/breakhis\n",
                    "    else:\n",
                    "        print('⚠️ Vui lòng upload file colab_binary_payload.zip lên thư mục /content của Colab!')"
                ]
            },
            # ===== CELL 4: Download dataset from Kaggle =====
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 2.1] TỰ ĐỘNG TẢI DỮ LIỆU BREAKHIS TỪ KAGGLE\n",
                    "import os\n",
                    "from pathlib import Path\n",
                    "\n",
                    "# ==============================================================================\n",
                    "# 👉 NHẬP TÀI KHOẢN VÀ KEY KAGGLE CỦA BẠN TRỰC TIẾP TẠI ĐÂY:\n",
                    "# (Lấy từ file kaggle.json: username và key dán vào 2 dòng dưới)\n",
                    "# ==============================================================================\n",
                    "os.environ['KAGGLE_USERNAME'] = \"dien_username_vao_day\"  # Ví dụ: \"nguyenvana\"\n",
                    "os.environ['KAGGLE_KEY']      = \"dien_key_vao_day\"       # Ví dụ: \"da1234567890abcdef...\"\n",
                    "# ==============================================================================\n",
                    "\n",
                    "DATA_DIR = Path('/content/breakhis/data')\n",
                    "DATA_DIR.mkdir(parents=True, exist_ok=True)\n",
                    "\n",
                    "# Kiểm tra xem dữ liệu đã có sẵn chưa\n",
                    "data_found = False\n",
                    "DATA_ROOT = None\n",
                    "for check_path in [\n",
                    "    '/content/breakhis/data/BreaKHis_v1/BreaKHis_v1',\n",
                    "    '/content/breakhis/data/BreaKHis_v1',\n",
                    "    '/content/drive/MyDrive/breakhis_backup/data/BreaKHis_v1',\n",
                    "]:\n",
                    "    if os.path.exists(check_path):\n",
                    "        DATA_ROOT = check_path\n",
                    "        data_found = True\n",
                    "        print(f'✅ Đã phát hiện dữ liệu sẵn sàng tại: {DATA_ROOT}')\n",
                    "        break\n",
                    "\n",
                    "if not data_found:\n",
                    "    print('⏳ Đang tiến hành tải bộ dữ liệu BreaKHis từ Kaggle bằng API key...')\n",
                    "    !pip install -q kaggle\n",
                    "    !kaggle datasets download -d ambarish/breakhis -p /content/breakhis/data/ --unzip\n",
                    "    for candidate in [\n",
                    "        '/content/breakhis/data/BreaKHis_v1/BreaKHis_v1',\n",
                    "        '/content/breakhis/data/BreaKHis_v1',\n",
                    "    ]:\n",
                    "        if os.path.exists(candidate):\n",
                    "            DATA_ROOT = candidate\n",
                    "            data_found = True\n",
                    "            break\n",
                    "\n",
                    "print(f'🎯 ĐƯỜNG DẪN DỮ LIỆU ĐỂ HUẤN LUYỆN: {DATA_ROOT}')"
                ]
            },
            # ===== CELL 5: TRAIN - Gradual Unfreezing =====
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    f"# [BƯỚC 3] HUẤN LUYỆN GRADUAL UNFREEZING: {cfg['model_name'].upper()}\n",
                    f"# Mở khóa dần dần từ lớp cuối → lớp đầu, mỗi {cfg['unfreeze_every']} epoch mở 1 stage\n",
                    f"# Tham số giữ nguyên như lần chạy Warmup cũ: LR={cfg['lr']}, WD={cfg['weight_decay']}, Dropout={cfg['dropout']}\n",
                    "\n",
                    f"!cd /content/breakhis && python -m src.gradual_train \\\n",
                    f"    --data-root \"$DATA_ROOT\" \\\n",
                    f"    --backbone {cfg['model_name']} \\\n",
                    f"    --task binary \\\n",
                    f"    --epochs {cfg['epochs']} \\\n",
                    f"    --batch-size {cfg['batch_size']} \\\n",
                    f"    --lr {cfg['lr']} \\\n",
                    f"    --weight-decay {cfg['weight_decay']} \\\n",
                    f"    --dropout {cfg['dropout']} \\\n",
                    f"    --num-workers 2 \\\n",
                    f"    --no-stain-norm \\\n",
                    f"    --grad-clip {cfg['grad_clip']} \\\n",
                    f"    --early-stop-patience {cfg['early_stop_patience']} \\\n",
                    f"    --unfreeze-every {cfg['unfreeze_every']} \\\n",
                    f"    --sync-dir \"$DRIVE_BACKUP\" \\\n",
                    f"    --out models/gradual_{cfg['model_name']}"
                ]
            },
            # ===== CELL 6: Hiển thị kết quả =====
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 4] HIỂN THỊ KẾT QUẢ VÀ SO SÁNH\n",
                    "import json\n",
                    "from IPython.display import display, Image\n",
                    "\n",
                    f"result_dir = '/content/breakhis/models/gradual_{cfg['model_name']}'\n",
                    "\n",
                    "# Đọc summary\n",
                    "with open(f'{result_dir}/summary.json') as f:\n",
                    "    summary = json.load(f)\n",
                    "print('📊 KẾT QUẢ GRADUAL UNFREEZING:')\n",
                    "for k, v in summary.items():\n",
                    "    print(f'  {k}: {v}')\n",
                    "\n",
                    "# Hiển thị biểu đồ\n",
                    "print('\\n📈 BIỂU ĐỒ HUẤN LUYỆN:')\n",
                    "display(Image(f'{result_dir}/training_curves.png'))\n",
                    "\n",
                    "# Đọc lịch trình mở khóa\n",
                    "with open(f'{result_dir}/unfreeze_schedule.json') as f:\n",
                    "    schedule = json.load(f)\n",
                    "print('\\n📋 LỊCH TRÌNH MỞ KHÓA ĐÃ THỰC HIỆN:')\n",
                    "for s in schedule:\n",
                    "    print(f\"  Epoch {s['start_epoch']}-{s['end_epoch']}: {s['label']}\")"
                ]
            },
        ],
        "metadata": {
            "accelerator": "GPU",
            "colab": {
                "provenance": []
            },
            "language_info": {
                "name": "python"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 0
    }

    file_path = out_dir / cfg["filename"]
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2, ensure_ascii=False)
    print(f"✅ Đã tạo: {file_path}")

resnet_source = Path(__file__).resolve().parent / "notebooks/colab_missing_freezing_models.ipynb"
if not resnet_source.exists():
    raise FileNotFoundError("Chạy generate_missing_colab.py trước để dựng notebook ResNet tự chứa mã nguồn.")
shutil.copy2(resnet_source, out_dir / "gradual_resnet50.ipynb")
print("\nHoàn thành 5 notebook Gradual: 4 legacy + ResNet-50 complete_v1 (đã có kết quả).")
