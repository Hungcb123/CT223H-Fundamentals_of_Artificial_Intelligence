#!/usr/bin/env python3
"""
Tạo 5 notebook Colab được tối ưu hóa chiến lược riêng biệt cho từng mô hình:
1. ResNet-50: Classic CNN Baseline (CVPR 2016)
2. ConvNeXt-Tiny: Next-Gen ConvNet (Meta AI CVPR 2022)
3. MobileNetV4-Medium: SOTA Mobile/Edge CNN (Google ECCV 2024 / 2025)
4. CAFormer-S18: SOTA Hybrid Conv+Attention (CVPR 2023)
5. EVA-02-Tiny: SOTA Pure ViT with SwiGLU (CVPR 2024)
"""

import json
from pathlib import Path

out_dir = Path(__file__).resolve().parent / "notebooks/5_selected_models"
out_dir.mkdir(parents=True, exist_ok=True)

models_config = [
    {
        "filename": "model1_resnet50.ipynb",
        "model_name": "resnet50",
        "title": "ResNet-50 (Mốc chuẩn CNN cổ điển - CVPR 2016)",
        "strategy_desc": (
            "• Chiến lược: Baseline tham chiếu cổ điển.\n"
            "• Learning Rate: 3e-4 (chuẩn CNN).\n"
            "• Freeze Epochs: 1 (warmup 1 epoch nhẹ cho head).\n"
            "• Weight Decay: 1e-4 | Dropout: 0.2 | Gradient Clip: 1.0."
        ),
        "epochs": 20,
        "batch_size": 32,
        "lr": "3e-4",
        "freeze_epochs": 1,
        "weight_decay": "1e-4",
        "dropout": 0.2,
        "grad_clip": 1.0,
        "early_stop_patience": 8,
    },
    {
        "filename": "model2_convnext_tiny.ipynb",
        "model_name": "convnext_tiny",
        "title": "ConvNeXt-Tiny (CNN thế hệ mới cải tiến theo ViT - Meta AI CVPR 2022)",
        "strategy_desc": (
            "• Chiến lược: Khắc phục sốc gradient (từng bị sập hầm ở epoch 6).\n"
            "• Learning Rate: 1.5e-4 (giảm 50% để ổn định LayerNorm & 7x7 Depthwise Conv).\n"
            "• Freeze Epochs: 2 (khóa 2 epoch đầu warmup head, sau đó fine-tuning vi sai).\n"
            "• Weight Decay: 1e-3 | Dropout: 0.25 | Gradient Clip: 1.0."
        ),
        "epochs": 25,
        "batch_size": 32,
        "lr": "1.5e-4",
        "freeze_epochs": 2,
        "weight_decay": "1e-3",
        "dropout": 0.25,
        "grad_clip": 1.0,
        "early_stop_patience": 10,
    },
    {
        "filename": "model3_mobilenetv4_medium.ipynb",
        "model_name": "mobilenetv4_medium",
        "title": "MobileNetV4-Medium (Google ECCV 2024 / 2025 - Universal Inverted Bottleneck)",
        "strategy_desc": (
            "• Chiến lược: Tối ưu kiến trúc di động/biên hiện đại nhất của Google.\n"
            "• Khối UIB (Universal Inverted Bottleneck) linh hoạt thích ứng đặc trưng.\n"
            "• Learning Rate: 2e-4 | Freeze Epochs: 2 (khởi động head).\n"
            "• Weight Decay: 1e-3 | Dropout: 0.2 | Gradient Clip: 1.0."
        ),
        "epochs": 25,
        "batch_size": 32,
        "lr": "2e-4",
        "freeze_epochs": 2,
        "weight_decay": "1e-3",
        "dropout": 0.2,
        "grad_clip": 1.0,
        "early_stop_patience": 10,
    },
    {
        "filename": "model4_caformer_s18.ipynb",
        "model_name": "caformer_s18",
        "title": "CAFormer-S18 (Kiến trúc Lai Conv + Transformer SOTA - CVPR 2023)",
        "strategy_desc": (
            "• Chiến lược: Triệt tiêu 'răng cá sấu' và kìm hãm Overfitting cuối chu kỳ.\n"
            "• Model này từng đạt 95.4% Image Acc và 100% Patient Acc nhưng bị dao động.\n"
            "• Learning Rate: 1e-4 (giảm 3x để bước nhảy êm mượt tuyệt đối).\n"
            "• Freeze Epochs: 2 (Backbone học 1e-5, Head học 1e-4).\n"
            "• Weight Decay: 1e-2 (tăng 100x kìm hãm tham số Attention) | Dropout: 0.3 | Grad Clip: 1.0."
        ),
        "epochs": 25,
        "batch_size": 32,
        "lr": "1e-4",
        "freeze_epochs": 2,
        "weight_decay": "1e-2",
        "dropout": 0.3,
        "grad_clip": 1.0,
        "early_stop_patience": 10,
    },
    {
        "filename": "model5_eva02_tiny.ipynb",
        "model_name": "eva02_tiny",
        "title": "EVA-02-Tiny (Pure ViT tối tân nhất với SwiGLU & Sub-LN - BAAI CVPR 2024)",
        "strategy_desc": (
            "• Chiến lược: Tối ưu cho hàm kích hoạt SwiGLU và cơ chế Attention toàn cục.\n"
            "• Model này từng đạt 95.2% Image Acc và 100% Patient Acc qua 16 epoch.\n"
            "• Learning Rate: 8e-5 (tỷ lệ vàng cho SwiGLU ViT để tránh văng cực tiểu).\n"
            "• Freeze Epochs: 3 (warmup kỹ 3 epoch cho classifier head).\n"
            "• Weight Decay: 2e-2 (chuẩn AdamW cho ViT) | Dropout: 0.3 | Grad Clip: 1.0 | Patience: 12."
        ),
        "epochs": 25,
        "batch_size": 32,
        "lr": "8e-5",
        "freeze_epochs": 3,
        "weight_decay": "2e-2",
        "dropout": 0.3,
        "grad_clip": 1.0,
        "early_stop_patience": 12,
    },
]

for cfg in models_config:
    nb = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# 🚀 Colab Runner: Huấn luyện {cfg['title']}\n",
                    f"> **Phân loại**: Nhị phân BreaKHis (Lành tính - Benign vs Ác tính - Malignant).\n",
                    f"> **Chiến lược tối ưu riêng biệt**:\n",
                    f"{cfg['strategy_desc']}\n",
                    f"> **Đồng bộ tự động**: Tức thời đồng bộ `best.pt`, `last.pt`, `history.csv`, `training_curves.png` sang Google Drive."
                ]
            },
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
                    f"DRIVE_BACKUP = '/content/drive/MyDrive/breakhis_backup/{cfg['model_name']}'\n",
                    "os.makedirs(DRIVE_BACKUP, exist_ok=True)\n",
                    "print(f'✅ Thư mục lưu checkpoint trên Drive: {DRIVE_BACKUP}')"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 2] Cài đặt thư viện & chuẩn bị mã nguồn đã tích hợp Gradient Clipping\n",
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
                    "# Kiểm tra xem dữ liệu đã có sẵn từ trước hoặc trên Drive chưa\n",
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
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    f"# [BƯỚC 3] TIẾN HÀNH HUẤN LUYỆN: {cfg['model_name'].upper()}\n",
                    f"# Áp dụng chiến lược tối ưu: LR={cfg['lr']}, Freeze={cfg['freeze_epochs']}ep, WeightDecay={cfg['weight_decay']}, Dropout={cfg['dropout']}\n",
                    f"!python -m src.train \\\n",
                    f"    --data-root \"$DATA_ROOT\" \\\n",
                    f"    --backbone {cfg['model_name']} \\\n",
                    f"    --task binary \\\n",
                    f"    --epochs {cfg['epochs']} \\\n",
                    f"    --batch-size {cfg['batch_size']} \\\n",
                    f"    --lr {cfg['lr']} \\\n",
                    f"    --freeze-epochs {cfg['freeze_epochs']} \\\n",
                    f"    --weight-decay {cfg['weight_decay']} \\\n",
                    f"    --dropout {cfg['dropout']} \\\n",
                    f"    --num-workers 2 \\\n",
                    f"    --no-stain-norm \\\n",
                    f"    --grad-clip {cfg['grad_clip']} \\\n",
                    f"    --early-stop-patience {cfg['early_stop_patience']} \\\n",
                    f"    --sync-dir \"$DRIVE_BACKUP\" \\\n",
                    f"    --out models/{cfg['model_name']}"
                ]
            }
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

print("\n🎉 Hoàn thành tạo 5 notebook tối ưu hóa cho Colab!")
