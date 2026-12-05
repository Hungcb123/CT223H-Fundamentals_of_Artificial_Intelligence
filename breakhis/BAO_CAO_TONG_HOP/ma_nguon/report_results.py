"""Load saved experiments and draw figures without hand-entered test metrics."""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODELS = ["convnext_tiny", "caformer_s18", "mobilenetv4_medium", "eva02_tiny", "resnet50"]
NAMES = dict(zip(MODELS, ["ConvNeXt-Tiny", "CAFormer-S18", "MobileNetV4-Medium", "EVA02-Tiny", "ResNet-50"]))
GRADUAL_DIR = ROOT / "notebooks/gradual_unfreezing/result"


def load_runs():
    import pandas as pd
    tree = ast.parse((ROOT / "generate_5_selected_notebooks.py").read_text())
    configs = next(ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "models_config" for t in n.targets))
    templates = {c["model_name"]: c for c in configs}
    runs = {}
    for strategy in ("warmup", "gradual"):
        for model in MODELS:
            if strategy == "warmup":
                matches = list((ROOT / "notebooks/5_selected_models" / model).rglob("summary.json"))
                if len(matches) != 1:
                    raise ValueError(f"Expected one warmup summary for {model}: {matches}")
                folder = matches[0].parent
            elif model == "resnet50":
                folder = ROOT / "notebooks/missing/missing_v1/gradual_resnet50"
            else:
                folder = GRADUAL_DIR / f"gradual_{model}"
            summary = json.loads((folder / "summary.json").read_text())
            histories = list(folder.glob("history*.csv"))
            if len(histories) != 1:
                raise ValueError(f"Expected one history CSV in {folder}")
            history = pd.read_csv(histories[0])
            if len(history) != summary["epochs_run"] or history.epoch.duplicated().any():
                raise ValueError(f"Inconsistent epoch history in {folder}")
            best = history.sort_values(["val_pat_acc", "val_loss"], ascending=[False, True]).iloc[0]
            if abs(best.val_pat_acc - summary["best_val_pat_acc"]) > 1e-9:
                raise ValueError(f"Validation summary disagrees with history in {folder}")
            cfg_file = folder / "config.json"
            if cfg_file.exists():
                config = json.loads(cfg_file.read_text())
                config_source = str(cfg_file.relative_to(ROOT))
            else:
                c = templates[model]
                config = {k: c[k] for k in ("epochs", "batch_size", "lr", "weight_decay", "dropout", "freeze_epochs", "early_stop_patience")}
                config.update(backbone=model, task="binary", seed=42, use_stain_norm=False)
                config_source = "generate_5_selected_notebooks.py (template; original config.json missing)"
            runs[strategy, model] = dict(folder=folder, summary=summary, history=history,
                history_file=histories[0], config=config, config_source=config_source,
                version=summary.get("schedule_version", "legacy" if strategy == "gradual" else "warmup"),
                best_epoch=int(best.epoch), best_val_loss=float(best.val_loss))
    return runs


def result_rows(runs):
    rows = []
    for (strategy, model), r in runs.items():
        s = r["summary"]
        rows.append(dict(model=model, model_name=NAMES[model], strategy=strategy, schedule_version=r["version"],
            **{k: s[k] for k in ("test_loss", "test_img_acc", "test_pat_acc", "best_val_pat_acc", "epochs_run")},
            best_epoch=r["best_epoch"], best_val_loss=r["best_val_loss"],
            mean_epoch_secs=float(r["history"].secs.mean()), total_train_secs=float(r["history"].secs.sum()),
            source=str(r["folder"].relative_to(ROOT))))
    return rows


def make_metric_chart(runs, target):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import numpy as np
    fig, axes = plt.subplots(1, 3, figsize=(18, 5.5), layout="constrained")
    x = np.arange(len(MODELS))
    for ax, key, title, scale in zip(axes, ("test_loss", "test_img_acc", "test_pat_acc"),
            ("Test cross-entropy loss", "Test image accuracy (%)", "Test patient accuracy (%)"), (1, 100, 100)):
        for offset, strategy, color in [(-0.19, "warmup", "#2563eb"), (0.19, "gradual", "#15803d")]:
            vals = [runs[strategy, m]["summary"][key] * scale for m in MODELS]
            bars = ax.bar(x + offset, vals, 0.38, label=strategy.title(), color=color)
            ax.bar_label(bars, fmt="%.3f" if scale == 1 else "%.2f", fontsize=8, padding=3)
        ax.set_xticks(x, [NAMES[m].replace("-Medium", "-M") for m in MODELS], rotation=22, ha="right")
        ax.set_title(title)
        ax.set_ylim(0, 105 if scale == 100 else 0.72)
        ax.grid(axis="y", alpha=0.2)
        ax.set_axisbelow(True)
        ax.legend()
    fig.suptitle("Five models: Warmup vs Gradual | ResNet gradual: complete_v1; other gradual runs: legacy", fontsize=12)
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=200)
    plt.close(fig)


def make_curve_chart(runs, target, models=None):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    models = MODELS if models is None else models
    fig, axes = plt.subplots(len(models), 3, figsize=(17, 3.1 * len(models)), squeeze=False, layout="constrained")
    for row, model in enumerate(models):
        for strategy, color in [("warmup", "#2563eb"), ("gradual", "#15803d")]:
            h = runs[strategy, model]["history"]
            for col, (val, tr, title, scale) in enumerate([
                ("val_loss", "train_loss", "Loss", 1),
                ("val_img_acc", "train_img_acc", "Image accuracy (%)", 100),
                ("val_pat_acc", "train_pat_acc", "Patient accuracy (%)", 100)]):
                ax = axes[row, col]
                ax.plot(h.epoch, h[tr] * scale, "--", alpha=0.5, color=color, label=f"{strategy} train")
                ax.plot(h.epoch, h[val] * scale, color=color, label=f"{strategy} val")
                ax.set_title(f"{NAMES[model]} — {title}")
                ax.set_xlabel("Epoch (0-based)")
                ax.grid(alpha=0.2)
                if scale == 100:
                    ax.set_ylim(0, 105)
                if strategy == "gradual":
                    for epoch in [4, 8, 12, 16]:
                        ax.axvline(epoch, color="gray", ls=":", alpha=0.4)
                ax.legend(fontsize=7, ncol=2)
    fig.suptitle("Recorded training/validation curves; dashed gray lines: gradual phase boundaries")
    target = Path(target)
    target.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(target, dpi=160)
    plt.close(fig)
