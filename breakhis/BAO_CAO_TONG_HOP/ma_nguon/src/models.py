"""Model factory for BreakHis classifiers.

We support three backbones (all via timm so the input size and channel layout
are consistent), each with a fresh classification head:

  - ``resnet50``         — ImageNet baseline
  - ``efficientnet_b3``  — strong mid-size CNN
  - ``swin_tiny``        — Swin-T transformer, current SOTA family on histology

The ``build_model`` entry point also returns the recommended preprocessing
config (input size, mean/std) so train.py and evaluate.py can stay consistent
without hard-coding values per backbone.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import torch
import torch.nn as nn

try:
    import timm
except ImportError as exc:  # pragma: no cover
    raise ImportError(
        "timm is required for src.models — install with `pip install timm`."
    ) from exc


BackboneName = Literal[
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


@dataclass
class ModelSpec:
    name: BackboneName
    input_size: int
    mean: tuple[float, float, float]
    std: tuple[float, float, float]
    timm_name: str


# Canonical configs. Keep input sizes modest — BreakHis is 700x460 native and
# crops/resizes are common in the literature.
SPECS: dict[BackboneName, ModelSpec] = {
    # --- Mốc chuẩn kinh điển (Classic Benchmarks) ---
    "resnet50": ModelSpec(
        name="resnet50", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="resnet50",
    ),
    "densenet121": ModelSpec(
        name="densenet121", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="densenet121",
    ),
    "efficientnet_b3": ModelSpec(
        name="efficientnet_b3", input_size=300,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="efficientnet_b3",
    ),

    # --- CNN thế hệ mới (Next-Gen ConvNets) ---
    "convnext_tiny": ModelSpec(
        name="convnext_tiny", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="convnext_tiny",
    ),
    "convnextv2_tiny": ModelSpec(
        name="convnextv2_tiny", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="convnextv2_tiny",
    ),
    "mobilenetv4_medium": ModelSpec(
        name="mobilenetv4_medium", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="mobilenetv4_conv_medium",
    ),

    # --- Vision Transformers thuần túy & phân cấp (ViT & Swin) ---
    "swin_tiny": ModelSpec(
        name="swin_tiny", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="swin_tiny_patch4_window7_224",
    ),
    "deit3_small": ModelSpec(
        name="deit3_small", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="deit3_small_patch16_224",
    ),
    "eva02_tiny": ModelSpec(
        name="eva02_tiny", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="eva02_tiny_patch14_224",
    ),

    # --- Mô hình lai (Hybrid CNN-Transformer / Multi-Axis) ---
    "maxvit_tiny": ModelSpec(
        name="maxvit_tiny", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="maxvit_tiny_tf_224",
    ),
    "caformer_s18": ModelSpec(
        name="caformer_s18", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="caformer_s18",
    ),
    "fastvit_s12": ModelSpec(
        name="fastvit_s12", input_size=224,
        mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225),
        timm_name="fastvit_s12",
    ),
}


class BreakHisClassifier(nn.Module):
    """Backbone + dropout + linear head."""

    def __init__(
        self,
        backbone: nn.Module,
        in_features: int,
        num_classes: int,
        dropout: float = 0.2,
    ) -> None:
        super().__init__()
        self.backbone = backbone
        self.dropout = nn.Dropout(dropout)
        self.head = nn.Linear(in_features, num_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        feats = self.backbone(x)
        return self.head(self.dropout(feats))

    def features(self, x: torch.Tensor) -> torch.Tensor:
        return self.backbone(x)


def build_model(
    backbone: BackboneName,
    num_classes: int,
    *,
    pretrained: bool = True,
    dropout: float = 0.2,
) -> tuple[BreakHisClassifier, ModelSpec]:
    """Construct a backbone + classification head and return ``(model, spec)``."""
    if backbone not in SPECS:
        raise ValueError(
            f"Unknown backbone {backbone!r}. Valid: {sorted(SPECS)}"
        )
    spec = SPECS[backbone]

    # ``num_classes=0`` makes timm strip its own head and return pooled features.
    body = timm.create_model(
        spec.timm_name,
        pretrained=pretrained,
        num_classes=0,
        global_pool="avg",
    )
    # Hỗ trợ lấy đúng số chiều đặc trưng (vd MobileNetV4 có head_hidden_size=1280 thay vì num_features=960)
    in_features = getattr(body, "head_hidden_size", None) or body.num_features
    model = BreakHisClassifier(body, in_features, num_classes, dropout=dropout)
    return model, spec


# -- Layer hooks for Grad-CAM ------------------------------------------------

def gradcam_target_layer(model: BreakHisClassifier, backbone: BackboneName) -> nn.Module:
    """Return the conv layer that Grad-CAM should hook for each backbone.

    For ResNet, this is the last bottleneck of stage 4 — the spatial maps still
    encode high-level features but haven't been globally pooled away.
    """
    body = model.backbone
    if backbone == "resnet50":
        return body.layer4[-1]
    if backbone == "efficientnet_b3":
        return body.conv_head
    if backbone == "swin_tiny":
        # Swin's last block — note that activations are token-shaped (B, N, C),
        # so the Grad-CAM utility must handle the reshape.
        return body.layers[-1].blocks[-1].norm1
    if backbone == "densenet121":
        # timm's DenseNet keeps features under body.features.denseblockN
        return body.features.denseblock4
    if backbone in ("convnext_tiny", "convnextv2_tiny"):
        return body.stages[-1].blocks[-1]
    if backbone in ("deit3_small", "eva02_tiny"):
        return body.blocks[-1].norm1
    if backbone in ("maxvit_tiny", "caformer_s18", "fastvit_s12"):
        return body.stages[-1].blocks[-1]
    if backbone == "mobilenetv4_medium":
        return body.conv_head
    # Generic fallback: last layer before pooling
    children = list(body.children())
    if children:
        return children[-1]
    raise ValueError(f"No Grad-CAM target registered for {backbone!r}")
