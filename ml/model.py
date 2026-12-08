from __future__ import annotations
import torch
from torch import nn
from torchvision.models import mobilenet_v3_small, MobileNet_V3_Small_Weights

from .config import Config


def build_model(cfg: Config) -> nn.Module:
    if cfg.backbone != "mobilenet_v3_small":
        raise ValueError(f"Unsupported backbone: {cfg.backbone}")
    weights = MobileNet_V3_Small_Weights.DEFAULT if cfg.pretrained else None
    model = mobilenet_v3_small(weights=weights)
    in_features = model.classifier[-1].in_features
    model.classifier[-1] = nn.Linear(in_features, cfg.num_classes)
    return model


def freeze_backbone(model: nn.Module) -> None:
    for p in model.features.parameters():
        p.requires_grad = False
    for p in model.classifier.parameters():
        p.requires_grad = True


def unfreeze_last_blocks(model: nn.Module, n_blocks: int = 4) -> None:
    # unfreeze last n blocks of features and classifier
    blocks = list(model.features.children())
    for b in blocks[-n_blocks:]:
        for p in b.parameters():
            p.requires_grad = True
    for p in model.classifier.parameters():
        p.requires_grad = True


def get_param_groups(model: nn.Module, lr_head: float, lr_backbone: float, weight_decay: float):
    head_params = [p for p in model.classifier.parameters() if p.requires_grad]
    backbone_params = [p for n, p in model.named_parameters() if p.requires_grad and not n.startswith("classifier.")]
    groups = []
    if backbone_params:
        groups.append({"params": backbone_params, "lr": lr_backbone, "weight_decay": weight_decay})
    if head_params:
        groups.append({"params": head_params, "lr": lr_head, "weight_decay": weight_decay})
    return groups
