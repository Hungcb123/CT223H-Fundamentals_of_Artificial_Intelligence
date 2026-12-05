#!/usr/bin/env python3
"""Build a standalone Colab notebook/script with current source embedded.

Run from any directory: python3 breakhis/generate_missing_colab.py
No model weights, dataset, environment files or credentials enter the payload.
"""
import base64
import io
import json
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parent

CONFIG = '''# Điền username và API key từ kaggle.json tại đây. Không in key ra output.
KAGGLE_USERNAME = ""
KAGGLE_KEY = ""
KAGGLE_DATASET = "ambarish/breakhis"

# ResNet-50 gradual đã hoàn tất; mặc định này dùng để tái lập run đã có.
# "all_missing" là kế hoạch mở rộng cũ: chạy lại ResNet + 8 lượt ngoài nhóm 5.
RUN_MODE = "resnet_only"  # "resnet_only", "all_missing", "custom"
CUSTOM_JOBS = ["gradual_resnet50"]  # Ví dụ: ["warmup_swin_tiny", "gradual_swin_tiny"]

USE_DRIVE = True  # Đặt False nếu chạy qua VS Code hoặc không muốn mount Drive.
RUN_TAG = "missing_v1"  # Đổi tên nếu muốn train lại; không ghi đè lượt đang dang dở.
WORK_DIR = "/content/breakhis_missing"
DRIVE_DIR = "/content/drive/MyDrive/breakhis_backup/missing_experiments"
DATA_ROOT_OVERRIDE = ""  # Điền thư mục data đã có nếu muốn bỏ qua tải Kaggle.
NUM_WORKERS = 2
'''

BOOTSTRAP = '''# Giải nén mã nguồn đi kèm; không cài thư viện, không cần upload payload zip.
import base64
import io
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

PROJECT = Path(WORK_DIR)
PROJECT.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(io.BytesIO(base64.b64decode(SOURCE_PAYLOAD))) as archive:
    archive.extractall(PROJECT)
sys.path.insert(0, str(PROJECT))
os.chdir(PROJECT)

DRIVE_READY = False
if USE_DRIVE:
    try:
        from google.colab import drive
        if not Path("/content/drive/MyDrive").is_dir():
            drive.mount("/content/drive")
        DRIVE_READY = Path("/content/drive/MyDrive").is_dir()
        if not DRIVE_READY:
            print("Không thấy MyDrive sau khi mount; chuyển sang lưu tại runtime.")
    except Exception as exc:
        print(f"Không mount được Google Drive ({type(exc).__name__}); chuyển sang lưu tại runtime.")
OUTPUT_ROOT = (Path(DRIVE_DIR) if DRIVE_READY else PROJECT / "results") / RUN_TAG
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
if not DRIVE_READY:
    print("Lưu cục bộ: hãy tải kết quả về trước khi runtime bị xóa.")

# Import fail-fast để bạn tự xử lý môi trường trước khi tải data.
import torch
import timm
import pandas as pd
from src.dataset import scan_directory, to_dataframe, split_summary
from src.models import build_model
from src.unfreezing import complete_backbone_stages
from src import train as warmup_trainer
from src import gradual_train as gradual_trainer
if not torch.cuda.is_available():
    raise RuntimeError("Hãy chọn GPU runtime trong Colab trước khi train.")
print("GPU:", torch.cuda.get_device_name(0), "| torch:", torch.__version__, "| timm:", timm.__version__)
print("Kết quả lưu tại:", OUTPUT_ROOT)
'''

DATA = '''# Dùng lại dữ liệu nếu có; chỉ tải khi không tìm thấy ảnh BreaKHis hợp lệ.
DATA_DIR = PROJECT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
candidates = [Path(DATA_ROOT_OVERRIDE)] if DATA_ROOT_OVERRIDE else [
    DATA_DIR,
    Path("/content/breakhis/data"),
    Path("/content/drive/MyDrive/breakhis_backup/data/BreaKHis_v1"),
]
DATA_ROOT = None
records = []
for candidate in candidates:
    if candidate.is_dir():
        records = scan_directory(candidate)
        if records:
            DATA_ROOT = candidate
            break

if DATA_ROOT is None:
    if DATA_ROOT_OVERRIDE:
        raise FileNotFoundError("DATA_ROOT_OVERRIDE không chứa ảnh BreaKHis hợp lệ.")
    if not KAGGLE_USERNAME.strip() or not KAGGLE_KEY.strip():
        raise ValueError("Điền KAGGLE_USERNAME và KAGGLE_KEY ở ô cấu hình.")
    os.environ["KAGGLE_USERNAME"] = KAGGLE_USERNAME.strip()
    os.environ["KAGGLE_KEY"] = KAGGLE_KEY.strip()
    subprocess.run([
        sys.executable, "-m", "kaggle", "datasets", "download",
        "-d", KAGGLE_DATASET, "-p", str(DATA_DIR), "--unzip",
    ], check=True)
    DATA_ROOT = DATA_DIR
    records = scan_directory(DATA_ROOT)
    if not records:
        raise FileNotFoundError("Tải xong nhưng không tìm thấy ảnh SOB_*.png hợp lệ.")

df = to_dataframe(records)
if df["filename"].duplicated().any():
    raise ValueError("Có ảnh trùng filename ở nhiều thư mục; hãy chỉ định đúng DATA_ROOT_OVERRIDE.")

# Ánh xạ filename -> fold trích từ splits_seed42.parquet của EVA02 Warmup cũ.
# Giữ nguyên cả danh sách ảnh và bệnh nhân, chỉ cập nhật đường dẫn trên Colab.
reference = json.loads((PROJECT / "reference_splits.json").read_text())
fold_by_filename = reference["fold_by_filename"]
if set(df.filename) != set(fold_by_filename):
    raise ValueError("Bộ ảnh khác lượt cũ (7.909 ảnh); không thể đối chiếu cùng split.")
df["__split__"] = df.filename.map(fold_by_filename)
splits = {name: df[df.__split__ == name].drop(columns="__split__").reset_index(drop=True)
          for name in ("train", "val", "test")}
patient_sets = [set(part.patient_id) for part in splits.values()]
if any(patient_sets[i] & patient_sets[j] for i in range(3) for j in range(i)):
    raise ValueError("Patient leakage trong reference split.")
print(split_summary(splits).to_string(index=False))
print("Data:", DATA_ROOT)
'''

TRAIN = '''# ResNet thuộc nhóm 5 đã đủ kết quả; bốn model khác là tùy chọn mở rộng ngoài nhóm.
# Mỗi cặp warmup/gradual dùng cùng LR, WD, dropout, batch và ngân sách 20 epoch.
# ResNet giữ LR/WD/dropout/batch như config Warmup cũ, gradual chạy đủ 20 epoch.
MODEL_CONFIGS = {
    "resnet50": dict(lr=3e-4, weight_decay=1e-4, dropout=0.2, batch_size=32, freeze_epochs=1),
    "swin_tiny": dict(lr=1e-4, weight_decay=1e-2, dropout=0.3, batch_size=32, freeze_epochs=2),
    "deit3_small": dict(lr=8e-5, weight_decay=2e-2, dropout=0.3, batch_size=32, freeze_epochs=3),
    "maxvit_tiny": dict(lr=1e-4, weight_decay=1e-2, dropout=0.3, batch_size=24, freeze_epochs=2),
    "convnextv2_tiny": dict(lr=1.5e-4, weight_decay=1e-3, dropout=0.25, batch_size=32, freeze_epochs=2),
}
MISSING_JOBS = {"gradual_resnet50": ("gradual", "resnet50")}
for backbone in ("swin_tiny", "deit3_small", "maxvit_tiny", "convnextv2_tiny"):
    for strategy in ("warmup", "gradual"):
        MISSING_JOBS[f"{strategy}_{backbone}"] = (strategy, backbone)
if RUN_MODE == "resnet_only":
    selected_jobs = ["gradual_resnet50"]
elif RUN_MODE == "all_missing":
    selected_jobs = list(MISSING_JOBS)
elif RUN_MODE == "custom":
    selected_jobs = CUSTOM_JOBS
else:
    raise ValueError("RUN_MODE phải là resnet_only, all_missing hoặc custom")
if not selected_jobs or any(job not in MISSING_JOBS for job in selected_jobs):
    raise ValueError(f"Tên job không hợp lệ. Chọn trong: {list(MISSING_JOBS)}")

print("Các lượt sẽ chạy:", selected_jobs)
rows = []
for job in selected_jobs:
    strategy, backbone = MISSING_JOBS[job]
    hp = MODEL_CONFIGS[backbone].copy()
    freeze_epochs = hp.pop("freeze_epochs")
    out = OUTPUT_ROOT / job
    common = dict(data_root=str(DATA_ROOT), out_dir=str(out), backbone=backbone,
                  task="binary", epochs=20, seed=42, num_workers=NUM_WORKERS,
                  use_stain_norm=False, grad_clip=1.0, early_stop_patience=20, **hp)
    if strategy == "warmup":
        cfg = warmup_trainer.TrainConfig(**common, freeze_epochs=freeze_epochs)
        trainer = warmup_trainer.train
    else:
        cfg = gradual_trainer.GradualTrainConfig(**common, unfreeze_every=4, complete_schedule=True)
        trainer = gradual_trainer.train

    # Một job hoàn tất được bỏ qua nếu cấu hình giống nhau. Lượt dang dở không
    # được coi là resume: trainer cũ không lưu optimizer/scheduler để resume.
    from dataclasses import asdict
    expected_config = json.loads(json.dumps(asdict(cfg)))
    if (out / "summary.json").exists():
        actual_config = json.loads((out / "config.json").read_text())
        if actual_config != expected_config:
            raise ValueError(f"{job}: cấu hình khác lượt đã lưu; đổi RUN_TAG để train mới.")
        summary = json.loads((out / "summary.json").read_text())
        print("Bỏ qua lượt đã hoàn tất:", job)
    else:
        if out.exists() and any(out.iterdir()):
            raise RuntimeError(f"{job} có kết quả dang dở. Đổi RUN_TAG để train lại từ đầu.")
        out.mkdir(parents=True, exist_ok=True)
        df.to_parquet(out / "splits_seed42.parquet", index=False)
        # Preflight không tải trọng số: kiểm tra đủ bốn group trước khi train.
        if strategy == "gradual":
            probe, _ = build_model(backbone, 2, pretrained=False, dropout=hp["dropout"])
            groups = complete_backbone_stages(probe, backbone)
            for phase, group in enumerate(reversed(groups), 1):
                print(f"Epoch {phase * 4}-{phase * 4 + 3}: mở {group['name']}")
            del probe
        summary = trainer(cfg)
    rows.append(dict(job=job, **summary))
    pd.DataFrame(rows).to_csv(OUTPUT_ROOT / "missing_results.csv", index=False)
    # Giải phóng VRAM giữa các lượt.
    import gc
    gc.collect()
    torch.cuda.empty_cache()

print(pd.DataFrame(rows).to_string(index=False))
print("Đã lưu best.pt, last.pt, history.csv, config.json, summary.json và biểu đồ tại:", OUTPUT_ROOT)
'''


def main():
    # Copy the actual saved folds rather than regenerate them with a new sklearn.
    import pandas as pd
    reference = pd.read_parquet(ROOT / "notebooks/5_selected_models/eva02_tiny/splits_seed42.parquet")
    assert not reference.filename.duplicated().any()
    fold_map = dict(zip(reference.filename, reference["__split__"]))
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for source in sorted((ROOT / "src").glob("*.py")):
            archive.write(source, f"src/{source.name}")
        archive.writestr("reference_splits.json", json.dumps({"fold_by_filename": fold_map}))
    payload = base64.b64encode(buffer.getvalue()).decode("ascii")
    bootstrap = "SOURCE_PAYLOAD = " + repr(payload) + "\n" + BOOTSTRAP
    introduction = """# Tái lập ResNet-50 gradual và các tùy chọn mở rộng — BreaKHis

Nhóm đối chiếu đã đủ **5 Warmup + 5 Gradual**, có kết quả ResNet-50 gradual.
Notebook được giữ để tái lập. Mặc định chạy lại **ResNet-50 gradual**;
`all_missing` là tên kế hoạch cũ, chạy lại ResNet và 8 lượt mở rộng tùy chọn cho
Swin, DeiT III, MaxViT, ConvNeXt V2. Các lượt đó không phải phần thiếu của nhóm 5.

Tự cài môi trường theo `requirements.txt`, thêm Kaggle CLI; chọn GPU runtime.
Notebook **không chạy pip install**. Điền Kaggle username/key và chạy các ô theo thứ tự.
Mã nguồn và split cũ đã được nhúng, không cần upload zip hoặc checkpoint.
Huấn luyện từ ImageNet pretrained, không tiếp tục từ checkpoint Warmup.

Gradual mới (`complete_v1`): head 0–3 → nhóm sâu nhất 4–7 → nhóm kế 8–11
→ nhóm kế 12–15 → toàn bộ backbone 16–19, giữ module đóng băng ở eval.
Lịch này đã sửa việc không mở hết backbone ở bản cũ; các kết quả cần ghi rõ phiên bản.
Lưu vào Drive mỗi epoch nếu mount thành công; nếu xác thực Drive lỗi thì chuyển sang
`/content/breakhis_missing/results/<RUN_TAG>/`. Khi lưu cục bộ, tải kết quả về trước
khi runtime bị xóa. Đặt `USE_DRIVE=False` để bỏ bước xác thực Drive.
`last.pt` không hỗ trợ tiếp tục optimizer khi ngắt phiên.
"""
    cells = [{"cell_type": "markdown", "metadata": {}, "source": introduction.splitlines(True)}]
    for code in [CONFIG, bootstrap, DATA, TRAIN]:
        cells.append({"cell_type": "code", "metadata": {}, "execution_count": None,
                      "outputs": [], "source": code.splitlines(True)})
    notebook = dict(cells=cells, metadata={"accelerator": "GPU", "colab": {"provenance": []},
                    "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                    "language_info": {"name": "python"}}, nbformat=4, nbformat_minor=0)
    target = ROOT / "notebooks/colab_missing_freezing_models.ipynb"
    target.write_text(json.dumps(notebook, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    script = ROOT / "colab_run_missing_freezing.py"
    script.write_text("# Generated by generate_missing_colab.py; edit configuration below.\n"
                      + "\n\n".join([CONFIG, bootstrap, DATA, TRAIN]), encoding="utf-8")
    print(target)
    print(script)


if __name__ == "__main__":
    main()
