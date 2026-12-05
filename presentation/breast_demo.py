"""Run the original Gradio classifier's inference function on a local image."""

import base64
from io import BytesIO
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[2] / "Project_UngThuVu"
MODELS = {
    "binary": "resnet50_binary_all",
    "subtype": "resnet50_subtype_rgb",
}
sys.path.insert(0, str(PROJECT))

from PIL import Image
import torch
from app import build_predict_fn


def main():
    torch.set_num_threads(min(4, torch.get_num_threads()))
    model = MODELS[sys.argv[1]]
    try:
        image = Image.open(BytesIO(sys.stdin.buffer.read()))
        if image.format not in {"PNG", "JPEG"} or image.width * image.height > 12_000_000:
            raise ValueError("unsupported image")
        image.load()
    except (OSError, ValueError, Image.DecompressionBombError):
        print(json.dumps({"error": "Hãy chọn ảnh PNG hoặc JPEG hợp lệ, tối đa 12 megapixel."}))
        return
    predict, config = build_predict_fn(PROJECT / "models" / model / "best.pt")
    scores, overlay = predict(image)
    target = BytesIO()
    overlay.save(target, format="PNG")
    print(json.dumps({
        "scores": sorted(scores.items(), key=lambda row: -row[1]),
        "overlay": base64.b64encode(target.getvalue()).decode("ascii"),
        "task": config.task,
    }))


if __name__ == "__main__":
    main()
