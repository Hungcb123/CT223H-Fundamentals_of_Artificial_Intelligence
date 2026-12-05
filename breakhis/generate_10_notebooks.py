#!/usr/bin/env python3
import json
from pathlib import Path

out_dir = Path("breakhis/notebooks/10_colab_models")
out_dir.mkdir(parents=True, exist_ok=True)

models_info = [
    ("acc1_swin_tiny", "swin_tiny", "Swin Transformer Tiny (ICCV Best Paper - Shifted Windows ViT)", 32, "3e-4"),
    ("acc2_deit3_small", "deit3_small", "DeiT III Small (Meta AI - Data-efficient Pure ViT)", 32, "3e-4"),
    ("acc3_eva02_tiny", "eva02_tiny", "EVA-02 Tiny (BAAI CVPR 2024 SOTA ViT with SwiGLU)", 32, "3e-4"),
    ("acc4_maxvit_tiny", "maxvit_tiny", "MaxViT Tiny (Google ECCV 2022 - Multi-Axis Hybrid ViT)", 24, "3e-4"),
    ("acc5_caformer_s18", "caformer_s18", "CAFormer S18 (MetaFormer Conv+Attention Hybrid)", 32, "3e-4"),
    ("acc6_fastvit_s12", "fastvit_s12", "FastViT S12 (Apple ICCV 2023 - RepMixer Fast Hybrid)", 32, "3e-4"),
    ("acc7_convnext_tiny", "convnext_tiny", "ConvNeXt Tiny (Meta AI CVPR 2022 - Next-Gen ConvNet)", 32, "3e-4"),
    ("acc8_convnextv2_tiny", "convnextv2_tiny", "ConvNeXt V2 Tiny (Meta AI CVPR 2023 with GRN)", 32, "3e-4"),
    ("acc9_mobilenetv4_medium", "mobilenetv4_medium", "MobileNetV4 Medium (Google ECCV 2024 Universal Inverted Bottleneck)", 32, "3e-4"),
    ("acc10_densenet121", "densenet121", "DenseNet-121 (Stanford / CheXNet Medical Benchmark Anchor)", 32, "3e-4"),
]

for filename, model_name, title, batch_size, lr in models_info:
    nb = {
        "cells": [
            {
                "cell_type": "markdown",
                "metadata": {},
                "source": [
                    f"# 🚀 Colab Runner: Huấn luyện {title}\n",
                    "> **Bài toán**: Phân loại Nhị phân Ung thư Vú (Benign vs Malignant) trên toàn bộ dữ liệu 7,909 ảnh.\n",
                    "> **Tự động lưu**: Checkpoint và nhật ký train được lưu tức thời sang Google Drive mỗi khi có kỷ lục mới.\n",
                    "> **Early Stopping**: Tự động dừng sớm sau 8 epoch không tăng độ chính xác bệnh nhân."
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
                    f"DRIVE_BACKUP = '/content/drive/MyDrive/breakhis_backup/{model_name}'\n",
                    "os.makedirs(DRIVE_BACKUP, exist_ok=True)\n",
                    "print(f'✅ Thư mục lưu trên Drive: {DRIVE_BACKUP}')"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 2] Cài đặt thư viện & chuẩn bị mã nguồn\n",
                    "!pip install -q timm albumentations pandas scikit-learn matplotlib seaborn\n",
                    "\n",
                    "# Tải hoặc giải nén code\n",
                    "import os\n",
                    "if not os.path.exists('/content/breakhis/src'):\n",
                    "    print('Vui lòng upload file colab_binary_payload.zip vào Colab hoặc kéo thả vào thư mục /content')\n",
                    "    !unzip -q -o /content/colab_binary_payload.zip -d /content/breakhis\n"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    "# [BƯỚC 2.1] Chuẩn bị Data BreaKHis\n",
                    "# Cách A: Nếu bạn có file zip trên Drive (ví dụ /content/drive/MyDrive/BreaKHis_v1.zip):\n",
                    "# !unzip -q /content/drive/MyDrive/BreaKHis_v1.zip -d /content/breakhis/data/\n",
                    "\n",
                    "# Cách B: Hoặc tải trực tiếp từ Kaggle bằng Kaggle API (mất ~20 giây):\n",
                    "# !pip install -q kaggle && kaggle datasets download -d ambarish/breakhis -p /content/breakhis/data/ --unzip\n",
                    "\n",
                    "import os\n",
                    "DATA_ROOT = '/content/breakhis/data/BreaKHis_v1/BreaKHis_v1'\n",
                    "if not os.path.exists(DATA_ROOT):\n",
                    "    DATA_ROOT = '/content/breakhis/data/BreaKHis_v1'\n",
                    "print('Đường dẫn data:', DATA_ROOT)"
                ]
            },
            {
                "cell_type": "code",
                "execution_count": None,
                "metadata": {},
                "outputs": [],
                "source": [
                    f"# [BƯỚC 3] BẮT ĐẦU HUẤN LUYỆN: {model_name.upper()}\n",
                    f"# Checkpoint và nhật ký sẽ tự động bắn thẳng sang Drive liên tục\n",
                    f"!python -m src.train \\\n",
                    f"    --data-root \"$DATA_ROOT\" \\\n",
                    f"    --backbone {model_name} \\\n",
                    f"    --task binary \\\n",
                    f"    --epochs 30 \\\n",
                    f"    --batch-size {batch_size} \\\n",
                    f"    --lr {lr} \\\n",
                    f"    --early-stop-patience 8 \\\n",
                    f"    --sync-dir \"$DRIVE_BACKUP\" \\\n",
                    f"    --out models/{model_name}"
                ]
            }
        ],
        "metadata": {
            "accelerator": "GPU",
            "colab": {"provenance": []},
            "language_info": {"name": "python"}
        },
        "nbformat": 4,
        "nbformat_minor": 0
    }
    nb_path = out_dir / f"{filename}.ipynb"
    with open(nb_path, "w", encoding="utf-8") as f:
        json.dump(nb, f, indent=2, ensure_ascii=False)
    print(f"✅ Đã tạo: {nb_path}")

print("🎉 Đã tạo trọn vẹn 10 file notebook con!")
