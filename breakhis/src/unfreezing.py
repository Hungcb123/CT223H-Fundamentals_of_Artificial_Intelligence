"""Four exhaustive backbone groups for the additional Colab experiments.

Groups run shallow to deep; the trainer opens them in reverse order. This
version deliberately lives alongside the historical stage partition so old
results retain their original meaning.
"""


def complete_backbone_stages(model, backbone):
    body = model.backbone
    if backbone == "resnet50":
        roots = [("layer1", "conv1", "bn1"), ("layer2",), ("layer3",), ("layer4",)]
    elif backbone == "swin_tiny":
        roots = [("patch_embed", "layers.0"), ("layers.1",), ("layers.2",), ("layers.3",)]
    elif backbone in {"convnextv2_tiny", "maxvit_tiny"}:
        roots = [("stem", "stages.0"), ("stages.1",), ("stages.2",), ("stages.3",)]
    elif backbone == "deit3_small":
        if len(body.blocks) != 12:
            raise ValueError("Expected 12 DeiT III blocks; check the installed timm model")
        roots = [
            ("patch_embed", "cls_token", "pos_embed", "blocks.0", "blocks.1", "blocks.2"),
            ("blocks.3", "blocks.4", "blocks.5"),
            ("blocks.6", "blocks.7", "blocks.8"),
            ("blocks.9", "blocks.10", "blocks.11"),
        ]
    else:
        raise ValueError(f"Complete schedule is not registered for {backbone!r}")

    groups = [{"name": " + ".join(r), "params": [], "description": ""} for r in roots]
    # Terminal normalization/feature-head parameters belong to the deepest
    # group. Fail on unexpected names rather than silently misgrouping layers.
    terminal = ("norm", "fc_norm", "head", "norm_pre")
    for name, param in body.named_parameters():
        matches = [i for i, prefixes in enumerate(roots)
                   if any(name == p or name.startswith(p + ".") for p in prefixes)]
        if not matches and any(name == p or name.startswith(p + ".") for p in terminal):
            matches = [3]
        if len(matches) != 1:
            raise ValueError(f"Cannot assign backbone parameter {name!r} to exactly one group")
        groups[matches[0]]["params"].append(param)

    ids = [id(p) for group in groups for p in group["params"]]
    if len(ids) != len(set(ids)) or set(ids) != {id(p) for p in body.parameters()}:
        raise ValueError("Backbone partition has duplicate or missing parameters")
    if any(not group["params"] for group in groups):
        raise ValueError("Expected four nonempty backbone groups")
    for group in groups:
        group["description"] = f"{sum(p.numel() for p in group['params']):,} parameters"
    return groups


def keep_frozen_modules_in_eval(model):
    """Stop frozen BatchNorm buffers and dropout changing during training."""
    for module in model.backbone.modules():
        params = list(module.parameters())
        if params and not any(p.requires_grad for p in params):
            module.eval()
