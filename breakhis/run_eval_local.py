#!/usr/bin/env python3
import os
import sys
import json
from pathlib import Path
import torch
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

project = Path(__file__).resolve().parent
data_root = project / "data/BreaKHis_v1"

os.chdir(project)
sys.path.insert(0, str(project))

from src.evaluate import evaluate_checkpoint

EXPERIMENTS = [
    ("efficientnet_b3", "binary"),
    ("efficientnet_b3", "subtype"),
    ("resnet50", "binary"),
    ("resnet50", "subtype"),
]

checkpoints = {}
for backbone, task in EXPERIMENTS:
    name = f"{backbone}_{task}_all"
    path = project / "models" / name / "best.pt"
    if not path.is_file():
        raise FileNotFoundError(f"Missing {path}")
    checkpoints[name] = path

output_root = project / "results/comparison_4"
output_root.mkdir(parents=True, exist_ok=True)

all_evals = {}
for name, path in checkpoints.items():
    model_out = output_root / name
    eval_json = model_out / "eval_test.json"
    if eval_json.exists():
        print(f"\n[SKIP] Đã có kết quả đánh giá cho {name}, bỏ qua tính toán lại.", flush=True)
        all_evals[name] = json.loads(eval_json.read_text())
        continue

    print(f"\n==========================================", flush=True)
    print(f"=== Đang đánh giá model: {name} ===", flush=True)
    print(f"==========================================", flush=True)
    result = evaluate_checkpoint(
        path,
        data_root=str(data_root),
        split="test",
        out_dir=model_out,
        batch_size=8,
    )
    all_evals[name] = result

print(f"\nĐã hoàn thành đánh giá toàn bộ {len(all_evals)} / {len(checkpoints)} model!\n", flush=True)

rows = []
for backbone, task in EXPERIMENTS:
    name = f"{backbone}_{task}_all"
    result_file = output_root / name / "eval_test.json"
    if not result_file.exists():
        continue
    ev = json.loads(result_file.read_text())
    rows.append({
        "backbone": backbone,
        "task": task,
        "image_acc": ev["image_level"]["accuracy"],
        "image_macro_f1": ev["image_level"]["macro_f1"],
        "patient_acc": ev["patient_level"]["accuracy"],
        "patient_macro_f1": ev["patient_level"]["macro_f1"],
        "n_patients": ev["patient_level"]["n_patients"],
    })

comparison = pd.DataFrame(rows)
csv_path = output_root / "model_comparison.csv"
comparison.to_csv(csv_path, index=False)
print("=== BẢNG KẾT QUẢ SO SÁNH 4 CHECKPOINT ===", flush=True)
print(comparison.to_string(index=False), flush=True)
print(f"\nĐã lưu file: {csv_path}", flush=True)

fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
for ax, task in zip(axes, ["binary", "subtype"]):
    part = comparison[comparison.task == task]
    sns.barplot(data=part, x="backbone", y="patient_acc", ax=ax, color="#3b82f6")
    ax.set(title=f"{task} — patient accuracy", xlabel="", ylabel="Accuracy", ylim=(0, 1))
    ax.tick_params(axis="x", rotation=20)
plt.tight_layout()
fig_path = output_root / "patient_accuracy.png"
fig.savefig(fig_path, dpi=160, bbox_inches="tight")
print(f"Đã lưu biểu đồ: {fig_path}", flush=True)
