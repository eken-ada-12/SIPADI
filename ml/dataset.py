from __future__ import annotations
from pathlib import Path
from typing import Dict, Tuple
import json
from PIL import Image
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms

from .config import Config, INDEX_TO_LABEL_ID, LABEL_ID_TO_INDEX, LABEL_NAMES


class RiceDataset(Dataset):
    def __init__(self, root: Path, transform=None):
        self.root = Path(root)
        self.transform = transform
        self.samples = []
        self.class_to_idx: Dict[str, int] = {}
        # class folders are label_id (0..7, missing 6)
        label_dirs = []
        for p in self.root.iterdir():
            if p.is_dir():
                try:
                    lid = int(p.name)
                except ValueError:
                    continue
                if lid in LABEL_ID_TO_INDEX:
                    label_dirs.append((LABEL_ID_TO_INDEX[lid], lid, p))
        label_dirs.sort(key=lambda x: x[0])
        for model_idx, lid, p in label_dirs:
            self.class_to_idx[str(lid)] = model_idx
            for img in sorted(p.rglob("*")):
                if img.is_file() and img.suffix.lower() in {".jpg",".jpeg",".png",".bmp",".webp",".tif",".tiff"}:
                    self.samples.append((img, model_idx))
        if not self.samples:
            raise RuntimeError(f"No images found in {self.root}")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        path, y = self.samples[idx]
        with Image.open(path) as im:
            im = im.convert("RGB")
        if self.transform:
            im = self.transform(im)
        return im, y, str(path)


def build_transforms(cfg: Config):
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(cfg.image_size, scale=(0.8, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.02),
        transforms.ToTensor(),
        transforms.Normalize(cfg.imagenet_mean, cfg.imagenet_std),
    ])
    eval_tf = transforms.Compose([
        transforms.Resize((cfg.image_size, cfg.image_size)),
        transforms.ToTensor(),
        transforms.Normalize(cfg.imagenet_mean, cfg.imagenet_std),
    ])
    return train_tf, eval_tf


def build_dataloaders(cfg: Config, batch_size: int | None = None):
    bs = batch_size or cfg.batch_size
    train_tf, eval_tf = build_transforms(cfg)
    train_ds = RiceDataset(cfg.train_dir, train_tf)
    val_ds = RiceDataset(cfg.val_dir, eval_tf)
    test_ds = RiceDataset(cfg.test_dir, eval_tf)
    # verify mapping
    expected = {str(lid): LABEL_ID_TO_INDEX[lid] for lid in INDEX_TO_LABEL_ID.values()}
    if train_ds.class_to_idx != expected:
        raise RuntimeError(f"Unexpected class mapping: {train_ds.class_to_idx} != {expected}")
    train_loader = DataLoader(train_ds, batch_size=bs, shuffle=True, num_workers=cfg.num_workers)
    val_loader = DataLoader(val_ds, batch_size=bs, shuffle=False, num_workers=cfg.num_workers)
    test_loader = DataLoader(test_ds, batch_size=bs, shuffle=False, num_workers=cfg.num_workers)
    return train_ds, val_ds, test_ds, train_loader, val_loader, test_loader


def save_class_names(cfg: Config):
    payload = []
    for idx, lid in INDEX_TO_LABEL_ID.items():
        payload.append({"index": idx, "label_id": lid, "name": LABEL_NAMES[lid]})
    cfg.class_names_path.parent.mkdir(parents=True, exist_ok=True)
    cfg.class_names_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return payload
