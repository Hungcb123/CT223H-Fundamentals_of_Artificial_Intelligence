#!/usr/bin/env python3
"""
Tự động tổng hợp và xếp hạng kết quả từ 10 mô hình huấn luyện song song:
- Đọc file summary.json và history.csv từ tất cả các thư mục model
- Xuất bảng so sánh tổng hợp (CSV & Markdown)
- Vẽ biểu đồ xếp hạng đối đầu 10 mô hình (Test Patient Acc, Test Image Acc, Test Loss)
"""

from __future__ import annotations

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent
MODELS_DIR = PROJECT_ROOT / "models"
RESULTS_DIR = PROJECT_ROOT / "results"
RESULTS_DIR.mkdir(parents=True, exist_ok=True)


def main():
    print("🔍 Đang quét toàn bộ thư mục models/ để gom kết quả 10 mô hình...")

    records = []
    for model_folder in sorted(MODELS_DIR.iterdir()):
        if not model_folder.is_dir():
            continue

        summary_file = model_folder / "summary.json"
        if not summary_file.is_file():
            continue

        try:
            with open(summary_file) as f:
                data = json.load(f)

            records.append({
                "model_name": model_folder.name,
                "best_val_pat_acc": data.get("best_val_pat_acc", 0.0) * 100,
                "test_pat_acc": data.get("test_pat_acc", 0.0) * 100,
                "test_img_acc": data.get("test_img_acc", 0.0) * 100,
                "test_loss": data.get("test_loss", 0.0),
                "epochs_run": data.get("epochs_run", 0),
            })
        except Exception as e:
            print(f"  [Bỏ qua] {model_folder.name}: {e}")

    if not records:
        print("⚠️ Chưa tìm thấy file summary.json nào trong models/. Hãy copy kết quả từ Google Drive về thư mục models/!")
        return

    df = pd.DataFrame(records)
    df = df.sort_values(by="test_pat_acc", ascending=False).reset_index(drop=True)

    print("\n" + "=" * 90)
    print("🏆 BẢNG XẾP HẠNG KẾT QUẢ ĐỐI ĐẦU CÁC MÔ HÌNH (BREAKHIS BINARY)")
    print("=" * 90)
    print(df.to_string(index=True))

    out_csv = RESULTS_DIR / "comparison_10_models.csv"
    df.to_csv(out_csv, index=False)
    print(f"\n✅ Đã lưu bảng kết quả: {out_csv}")

    # Vẽ biểu đồ xếp hạng
    plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))
    plt.subplots_adjust(wspace=0.3)

    # Bar chart 1: Patient Acc & Image Acc
    y = np.arange(len(df))
    h = 0.38
    ax1.barh(y - h/2, df["test_pat_acc"], h, label="Test Patient Acc (%)", color="#3b82f6", alpha=0.9)
    ax1.barh(y + h/2, df["test_img_acc"], h, label="Test Image Acc (%)", color="#10b981", alpha=0.8)
    ax1.set_yticks(y)
    ax1.set_yticklabels(df["model_name"], fontsize=10, fontweight="bold")
    ax1.invert_yaxis()  # Mô hình cao nhất ở trên cùng
    ax1.set_xlabel("Độ chính xác (%)", fontsize=11, fontweight="bold")
    ax1.set_title("1. Xếp hạng Độ chính xác Kiểm thử (Test Accuracy)", fontsize=12, fontweight="bold")
    ax1.legend(loc="lower right")
    ax1.grid(True, linestyle="--", alpha=0.5)

    for i, v in enumerate(df["test_pat_acc"]):
        ax1.text(v + 0.8, i - h/2, f"{v:.1f}%", va="center", fontsize=9, fontweight="bold", color="#1d4ed8")

    # Bar chart 2: Test Loss (càng thấp càng tốt)
    colors = plt.cm.RdYlGn_r(np.linspace(0.2, 0.8, len(df)))
    ax2.barh(y, df["test_loss"], 0.6, color=colors, edgecolor="black", linewidth=0.6)
    ax2.set_yticks(y)
    ax2.set_yticklabels(df["model_name"], fontsize=10, fontweight="bold")
    ax2.invert_yaxis()
    ax2.set_xlabel("Test Loss (Càng thấp càng tốt)", fontsize=11, fontweight="bold")
    ax2.set_title("2. Xếp hạng Hàm mất mát Kiểm thử (Test Loss)", fontsize=12, fontweight="bold")
    ax2.grid(True, linestyle="--", alpha=0.5)

    for i, v in enumerate(df["test_loss"]):
        ax2.text(v + 0.02, i, f"{v:.3f}", va="center", fontsize=9, fontweight="bold")

    plt.suptitle("📊 BÁO CÁO TỔNG KẾT ĐỐI ĐẦU 10 MÔ HÌNH THỊ GIÁC TRÊN BỘ DỮ LIỆU BREAKHIS",
                 fontsize=14, fontweight="bold", y=0.98)

    out_img = RESULTS_DIR / "comparison_10_models_ranking.png"
    plt.savefig(out_img, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"✅ Đã lưu biểu đồ xếp hạng: {out_img}")


if __name__ == "__main__":
    main()
