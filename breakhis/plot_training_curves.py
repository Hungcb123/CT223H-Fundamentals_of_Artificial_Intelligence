#!/usr/bin/env python3
"""
Tự động trích xuất toàn bộ dữ liệu nhật ký huấn luyện (Training Log) từ Colab
và vẽ biểu đồ trực quan hóa chi tiết:
1. Đường cong hàm mất mát (Loss Curves: Train Loss vs Val Loss + Test Loss)
2. Độ chính xác cấp bệnh nhân (Patient-level Accuracy)
3. Độ chính xác cấp ảnh (Image-level Accuracy)
4. So sánh trực diện ResNet-50 vs EfficientNet-B3 (Binary & Subtype)

Tự động khôi phục lại các file history.csv cho từng mô hình trong thư mục models/.
"""

import os
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Thiết lập đường dẫn thư mục dự án
SCRIPT_DIR = Path(__file__).resolve().parent
MODELS_DIR = SCRIPT_DIR / "models"
RESULTS_DIR = SCRIPT_DIR / "results/comparison_4"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. DỮ LIỆU ĐƯỢC TRÍCH XUẤT NGUYÊN BẢN TỪ LOG HUẤN LUYỆN
# ---------------------------------------------------------------------------

COLUMNS = [
    "epoch", "train_loss", "val_loss",
    "train_img_acc", "val_img_acc",
    "train_pat_acc", "val_pat_acc", "duration_sec"
]

DATA_RESNET50_BINARY = [
    (0,  0.470, 0.399, 0.780, 0.827, 0.946, 0.833, 163.4),
    (1,  0.286, 0.335, 0.877, 0.873, 1.000, 0.833, 159.0),
    (2,  0.250, 0.161, 0.902, 0.933, 0.982, 0.917, 163.2),  # Best
    (3,  0.213, 0.268, 0.915, 0.895, 1.000, 0.917, 159.6),
    (4,  0.202, 0.214, 0.919, 0.928, 1.000, 0.917, 161.8),
    (5,  0.164, 0.229, 0.930, 0.927, 1.000, 0.917, 157.4),
    (6,  0.170, 0.232, 0.929, 0.926, 1.000, 0.917, 161.7),
    (7,  0.147, 0.233, 0.941, 0.936, 1.000, 0.917, 160.0),
    (8,  0.135, 0.371, 0.948, 0.888, 1.000, 0.917, 161.4),
    (9,  0.135, 0.205, 0.945, 0.934, 1.000, 0.917, 160.7),
    (10, 0.117, 0.255, 0.957, 0.920, 1.000, 0.917, 156.9),
]

TEST_RESNET50_BINARY = {
    "test_loss": 0.476,
    "test_img_acc": 0.8128,
    "test_pat_acc": 0.8462,
    "best_epoch": 2,
    "training_time_min": 29.8,
}

DATA_RESNET50_SUBTYPE = [
    (0,  1.758, 1.663, 0.365, 0.338, 0.679, 0.250, 153.7),
    (1,  0.976, 1.936, 0.652, 0.281, 0.857, 0.250, 154.3),
    (2,  0.713, 1.676, 0.755, 0.384, 0.929, 0.417, 151.6),
    (3,  0.581, 1.596, 0.799, 0.471, 0.964, 0.500, 152.9),
    (4,  0.499, 1.523, 0.828, 0.477, 1.000, 0.333, 152.5),
    (5,  0.404, 1.763, 0.862, 0.478, 1.000, 0.500, 155.4),
    (6,  0.398, 1.657, 0.864, 0.511, 1.000, 0.667, 151.7),
    (7,  0.328, 1.930, 0.889, 0.500, 1.000, 0.667, 151.5),
    (8,  0.318, 1.516, 0.893, 0.532, 1.000, 0.667, 153.8),
    (9,  0.271, 1.663, 0.905, 0.529, 1.000, 0.500, 155.0),
    (10, 0.271, 1.474, 0.907, 0.558, 1.000, 0.750, 155.4),
    (11, 0.256, 1.324, 0.912, 0.584, 1.000, 0.833, 157.9),  # Best
    (12, 0.227, 1.735, 0.928, 0.531, 1.000, 0.500, 154.6),
    (13, 0.199, 1.493, 0.931, 0.572, 1.000, 0.500, 152.9),
    (14, 0.191, 1.668, 0.937, 0.555, 1.000, 0.583, 155.6),
    (15, 0.196, 1.537, 0.933, 0.556, 1.000, 0.667, 153.1),
    (16, 0.179, 1.588, 0.939, 0.560, 1.000, 0.583, 153.1),
    (17, 0.158, 1.646, 0.947, 0.555, 1.000, 0.583, 155.7),
    (18, 0.152, 1.634, 0.951, 0.546, 1.000, 0.583, 156.0),
    (19, 0.161, 1.452, 0.945, 0.592, 1.000, 0.750, 154.1),
]

TEST_RESNET50_SUBTYPE = {
    "test_loss": 2.451,
    "test_img_acc": 0.4173,
    "test_pat_acc": 0.4615,
    "best_epoch": 11,
    "training_time_min": 51.7,
}

DATA_EFFNET_BINARY = [
    (0,  0.308, 0.228, 0.862, 0.905, 0.982, 0.917, 209.1),
    (1,  0.162, 0.193, 0.940, 0.930, 1.000, 0.917, 193.0),
    (2,  0.124, 0.256, 0.952, 0.919, 1.000, 0.917, 194.4),
    (3,  0.125, 0.087, 0.954, 0.961, 1.000, 1.000, 194.6),  # Best
    (4,  0.094, 0.110, 0.964, 0.952, 1.000, 1.000, 197.7),
    (5,  0.093, 0.168, 0.965, 0.941, 1.000, 1.000, 195.4),
    (6,  0.080, 0.169, 0.972, 0.941, 1.000, 0.917, 197.0),
    (7,  0.068, 0.109, 0.974, 0.952, 1.000, 1.000, 197.2),
    (8,  0.058, 0.075, 0.979, 0.971, 1.000, 1.000, 197.1),
    (9,  0.057, 0.159, 0.980, 0.938, 1.000, 1.000, 195.6),
    (10, 0.042, 0.090, 0.985, 0.965, 1.000, 1.000, 198.4),
    (11, 0.034, 0.123, 0.987, 0.952, 1.000, 1.000, 203.4),
]

TEST_EFFNET_BINARY = {
    "test_loss": 0.371,
    "test_img_acc": 0.8869,
    "test_pat_acc": 0.9231,
    "best_epoch": 3,
    "training_time_min": 39.9,
}

DATA_EFFNET_SUBTYPE = [
    (0,  1.073, 2.042, 0.623, 0.352, 0.893, 0.417, 198.6),
    (1,  0.483, 1.349, 0.830, 0.509, 1.000, 0.500, 201.1),
    (2,  0.352, 1.750, 0.880, 0.543, 1.000, 0.750, 202.5),
    (3,  0.290, 1.911, 0.899, 0.497, 1.000, 0.583, 202.9),
    (4,  0.222, 1.846, 0.925, 0.519, 1.000, 0.667, 207.0),
    (5,  0.184, 1.580, 0.937, 0.560, 1.000, 0.667, 205.4),
    (6,  0.174, 1.604, 0.944, 0.569, 1.000, 0.833, 201.4),  # Best
    (7,  0.139, 1.897, 0.953, 0.523, 1.000, 0.583, 202.7),
    (8,  0.129, 1.986, 0.957, 0.522, 1.000, 0.583, 203.5),
    (9,  0.113, 1.802, 0.961, 0.536, 1.000, 0.583, 201.0),
    (10, 0.095, 1.662, 0.969, 0.575, 1.000, 0.583, 195.9),
    (11, 0.090, 1.991, 0.969, 0.531, 1.000, 0.667, 193.9),
    (12, 0.076, 1.628, 0.975, 0.608, 1.000, 0.667, 200.5),
    (13, 0.062, 1.277, 0.980, 0.665, 1.000, 0.833, 196.3),
    (14, 0.050, 1.745, 0.982, 0.628, 1.000, 0.833, 194.0),
]

TEST_EFFNET_SUBTYPE = {
    "test_loss": 2.666,
    "test_img_acc": 0.4095,
    "test_pat_acc": 0.4615,
    "best_epoch": 6,
    "training_time_min": 50.5,
}

EXPERIMENTS = {
    "resnet50_binary_all": {
        "title": "ResNet-50 (Binary: Benign vs Malignant)",
        "df": pd.DataFrame(DATA_RESNET50_BINARY, columns=COLUMNS),
        "test": TEST_RESNET50_BINARY,
        "color": "#1f77b4",
    },
    "efficientnet_b3_binary_all": {
        "title": "EfficientNet-B3 (Binary: Benign vs Malignant)",
        "df": pd.DataFrame(DATA_EFFNET_BINARY, columns=COLUMNS),
        "test": TEST_EFFNET_BINARY,
        "color": "#2ca02c",
    },
    "resnet50_subtype_all": {
        "title": "ResNet-50 (Subtype: 8 Phân lớp mô học)",
        "df": pd.DataFrame(DATA_RESNET50_SUBTYPE, columns=COLUMNS),
        "test": TEST_RESNET50_SUBTYPE,
        "color": "#ff7f0e",
    },
    "efficientnet_b3_subtype_all": {
        "title": "EfficientNet-B3 (Subtype: 8 Phân lớp mô học)",
        "df": pd.DataFrame(DATA_EFFNET_SUBTYPE, columns=COLUMNS),
        "test": TEST_EFFNET_SUBTYPE,
        "color": "#d62728",
    },
}

# ---------------------------------------------------------------------------
# 2. LƯU LẠI FILE HISTORY.CSV VÀO TỪNG THƯ MỤC MODEL
# ---------------------------------------------------------------------------
print("[1/3] Lưu khôi phục history.csv cho từng mô hình...")
for name, exp in EXPERIMENTS.items():
    model_dir = MODELS_DIR / name
    model_dir.mkdir(parents=True, exist_ok=True)
    csv_path = model_dir / "history.csv"
    exp["df"].to_csv(csv_path, index=False)
    print(f"  -> Đã tạo: {csv_path} ({len(exp['df'])} epochs)")


# ---------------------------------------------------------------------------
# 3. VẼ BIỂU ĐỒ TỔNG THỂ 4 MÔ HÌNH (LOSS + PATIENT ACC + IMAGE ACC)
# ---------------------------------------------------------------------------
print("[2/3] Đang vẽ biểu đồ huấn luyện chi tiết 4 mô hình...")

plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
fig, axes = plt.subplots(4, 3, figsize=(18, 16), sharex="row")
plt.subplots_adjust(hspace=0.35, wspace=0.22)

for row_idx, (name, exp) in enumerate(EXPERIMENTS.items()):
    df = exp["df"]
    test_info = exp["test"]
    epochs = df["epoch"]
    best_ep = test_info["best_epoch"]

    # --- Cột 1: LOSS (Train vs Val + Test Loss marker) ---
    ax_loss = axes[row_idx, 0]
    ax_loss.plot(epochs, df["train_loss"], "o-", color="#1f77b4", linewidth=2, label="Train Loss")
    ax_loss.plot(epochs, df["val_loss"], "s--", color="#d62728", linewidth=2, label="Val Loss")
    ax_loss.axvline(best_ep, color="green", linestyle=":", alpha=0.8, label=f"Best Model (Ep {best_ep})")
    ax_loss.scatter([epochs.iloc[-1]], [test_info["test_loss"]], color="purple", s=100, zorder=5, marker="*",
                    label=f"Test Loss ({test_info['test_loss']:.3f})")
    ax_loss.set_title(f"{exp['title']}\nĐường cong Hàm Mất Mát (Loss)", fontsize=11, fontweight="bold")
    ax_loss.set_ylabel("Loss", fontsize=10)
    ax_loss.set_xlabel("Epoch", fontsize=10)
    ax_loss.legend(loc="upper right", frameon=True, fontsize=8)
    ax_loss.grid(True, linestyle="--", alpha=0.6)

    # --- Cột 2: PATIENT ACCURACY ---
    ax_pat = axes[row_idx, 1]
    ax_pat.plot(epochs, df["train_pat_acc"] * 100, "o-", color="#2ca02c", linewidth=2, label="Train Pat Acc")
    ax_pat.plot(epochs, df["val_pat_acc"] * 100, "s--", color="#ff7f0e", linewidth=2, label="Val Pat Acc")
    ax_pat.axvline(best_ep, color="green", linestyle=":", alpha=0.8)
    ax_pat.scatter([epochs.iloc[-1]], [test_info["test_pat_acc"] * 100], color="purple", s=100, zorder=5, marker="*",
                    label=f"Test Pat Acc ({test_info['test_pat_acc']*100:.1f}%)")
    ax_pat.set_title(f"{exp['title']}\nĐộ chính xác cấp Bệnh nhân (%)", fontsize=11, fontweight="bold")
    ax_pat.set_ylabel("Patient Accuracy (%)", fontsize=10)
    ax_pat.set_xlabel("Epoch", fontsize=10)
    ax_pat.legend(loc="lower right", frameon=True, fontsize=8)
    ax_pat.grid(True, linestyle="--", alpha=0.6)
    ax_pat.set_ylim(-5, 105)

    # --- Cột 3: IMAGE ACCURACY ---
    ax_img = axes[row_idx, 2]
    ax_img.plot(epochs, df["train_img_acc"] * 100, "o-", color="#9467bd", linewidth=2, label="Train Img Acc")
    ax_img.plot(epochs, df["val_img_acc"] * 100, "s--", color="#8c564b", linewidth=2, label="Val Img Acc")
    ax_img.axvline(best_ep, color="green", linestyle=":", alpha=0.8)
    ax_img.scatter([epochs.iloc[-1]], [test_info["test_img_acc"] * 100], color="purple", s=100, zorder=5, marker="*",
                    label=f"Test Img Acc ({test_info['test_img_acc']*100:.1f}%)")
    ax_img.set_title(f"{exp['title']}\nĐộ chính xác cấp Ảnh (%)", fontsize=11, fontweight="bold")
    ax_img.set_ylabel("Image Accuracy (%)", fontsize=10)
    ax_img.set_xlabel("Epoch", fontsize=10)
    ax_img.legend(loc="lower right", frameon=True, fontsize=8)
    ax_img.grid(True, linestyle="--", alpha=0.6)
    ax_img.set_ylim(-5, 105)

plt.suptitle("BAO CAO TIEN TRINH HUAN LUYEN (BREAKHIS DATASET - GOOGLE COLAB LOG)",
             fontsize=15, fontweight="bold", y=0.995)

out_dashboard = RESULTS_DIR / "training_curves_all_models.png"
plt.savefig(out_dashboard, dpi=300, bbox_inches="tight")
plt.close()
print(f"  -> Đã lưu biểu đồ tổng hợp: {out_dashboard}")


# ---------------------------------------------------------------------------
# 4. VẼ BIỂU ĐỒ ĐỐI ĐẦU TRỰC DIỆN: RESNET-50 VS EFFICIENTNET-B3
# ---------------------------------------------------------------------------
print("[3/3] Đang vẽ biểu đồ đối đầu trực diện ResNet-50 vs EfficientNet-B3...")

fig, axes = plt.subplots(2, 2, figsize=(15, 11))
plt.subplots_adjust(hspace=0.28, wspace=0.25)

# 1. So sánh Loss bài toán Binary
ax1 = axes[0, 0]
df_r50_bin = EXPERIMENTS["resnet50_binary_all"]["df"]
df_eff_bin = EXPERIMENTS["efficientnet_b3_binary_all"]["df"]
ax1.plot(df_r50_bin["epoch"], df_r50_bin["val_loss"], "o-", color="#1f77b4", linewidth=2.2, label="ResNet-50 Val Loss")
ax1.plot(df_eff_bin["epoch"], df_eff_bin["val_loss"], "s-", color="#2ca02c", linewidth=2.2, label="EfficientNet-B3 Val Loss")
ax1.set_title("1. So sánh Val Loss (Bài toán Nhị phân: Lành vs Ác tính)", fontsize=12, fontweight="bold")
ax1.set_xlabel("Epoch", fontsize=11)
ax1.set_ylabel("Validation Loss", fontsize=11)
ax1.legend(frameon=True, fontsize=10)
ax1.grid(True, linestyle="--", alpha=0.6)

# 2. So sánh Val Patient Accuracy bài toán Binary
ax2 = axes[0, 1]
ax2.plot(df_r50_bin["epoch"], df_r50_bin["val_pat_acc"] * 100, "o-", color="#1f77b4", linewidth=2.2, label="ResNet-50 Val Pat Acc")
ax2.plot(df_eff_bin["epoch"], df_eff_bin["val_pat_acc"] * 100, "s-", color="#2ca02c", linewidth=2.2, label="EfficientNet-B3 Val Pat Acc")
ax2.set_title("2. So sánh Val Patient Accuracy (Bài toán Nhị phân)", fontsize=12, fontweight="bold")
ax2.set_xlabel("Epoch", fontsize=11)
ax2.set_ylabel("Độ chính xác Bệnh nhân (%)", fontsize=11)
ax2.legend(loc="lower right", frameon=True, fontsize=10)
ax2.grid(True, linestyle="--", alpha=0.6)
ax2.set_ylim(70, 105)

# 3. So sánh Kết quả trên Tập TEST (Test Loss & Accuracies)
ax3 = axes[1, 0]
models = ["ResNet-50 (Bin)", "EffNet-B3 (Bin)", "ResNet-50 (Sub)", "EffNet-B3 (Sub)"]
test_losses = [
    TEST_RESNET50_BINARY["test_loss"],
    TEST_EFFNET_BINARY["test_loss"],
    TEST_RESNET50_SUBTYPE["test_loss"],
    TEST_EFFNET_SUBTYPE["test_loss"],
]
test_pat_accs = [
    TEST_RESNET50_BINARY["test_pat_acc"] * 100,
    TEST_EFFNET_BINARY["test_pat_acc"] * 100,
    TEST_RESNET50_SUBTYPE["test_pat_acc"] * 100,
    TEST_EFFNET_SUBTYPE["test_pat_acc"] * 100,
]

x = np.arange(len(models))
width = 0.35

ax3_twin = ax3.twinx()
bar1 = ax3.bar(x - width/2, test_pat_accs, width, label="Test Patient Acc (%)", color="#3b82f6", alpha=0.85)
bar2 = ax3_twin.bar(x + width/2, test_losses, width, label="Test Loss", color="#ef4444", alpha=0.85)

ax3.set_ylabel("Test Patient Accuracy (%)", color="#1d4ed8", fontsize=11, fontweight="bold")
ax3_twin.set_ylabel("Test Loss", color="#b91c1c", fontsize=11, fontweight="bold")
ax3.set_xticks(x)
ax3.set_xticklabels(models, fontsize=10, fontweight="bold")
ax3.set_title("3. Đối đầu Kết quả Kiểm thử (Test Set)", fontsize=12, fontweight="bold")
ax3.grid(True, linestyle="--", alpha=0.4)
ax3.set_ylim(0, 110)

# Ghi chú giá trị trên cột
for b in bar1:
    h = b.get_height()
    ax3.annotate(f"{h:.1f}%", xy=(b.get_x() + b.get_width() / 2, h),
                 xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=9, fontweight="bold")
for b in bar2:
    h = b.get_height()
    ax3_twin.annotate(f"{h:.2f}", xy=(b.get_x() + b.get_width() / 2, h),
                      xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=9, fontweight="bold")

# 4. Thời gian huấn luyện (Training Time)
ax4 = axes[1, 1]
times = [
    TEST_RESNET50_BINARY["training_time_min"],
    TEST_EFFNET_BINARY["training_time_min"],
    TEST_RESNET50_SUBTYPE["training_time_min"],
    TEST_EFFNET_SUBTYPE["training_time_min"],
]
colors = ["#60a5fa", "#34d399", "#f59e0b", "#f87171"]
bars = ax4.bar(models, times, color=colors, width=0.55, edgecolor="black", linewidth=0.8)
ax4.set_title("4. Tổng thời gian huấn luyện trên Colab GPU (Phút)", fontsize=12, fontweight="bold")
ax4.set_ylabel("Thời gian (Phút)", fontsize=11)
ax4.set_xticks(range(len(models)))
ax4.set_xticklabels(models, fontsize=10, fontweight="bold")
ax4.grid(True, linestyle="--", alpha=0.6)

for b in bars:
    h = b.get_height()
    ax4.annotate(f"{h:.1f}m", xy=(b.get_x() + b.get_width() / 2, h),
                 xytext=(0, 3), textcoords="offset points", ha="center", va="bottom", fontsize=10, fontweight="bold")

plt.suptitle("BANG DOI DAU TRUC DIEN: RESNET-50 VS EFFICIENTNET-B3 (BREAKHIS)",
             fontsize=14, fontweight="bold", y=0.98)

out_headtohead = RESULTS_DIR / "head_to_head_loss_and_metrics.png"
plt.savefig(out_headtohead, dpi=300, bbox_inches="tight")
plt.close()
print(f"  -> Đã lưu biểu đồ đối đầu: {out_headtohead}")

print("\n🎉 HOÀN THÀNH TOÀN BỘ!")
