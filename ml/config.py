from __future__ import annotations
from dataclasses import dataclass, field, asdict
from pathlib import Path
import torch

ROOT = Path(__file__).resolve().parent.parent

# Active dataset labels are non-contiguous: 6 is deferred.
LABEL_IDS = [0, 1, 2, 3, 4, 5, 7]
LABEL_NAMES = {
    0: "Padi sehat",
    1: "Hawar daun bakteri (Bacterial Leaf Blight)",
    2: "Bercak cokelat (Brown Spot)",
    3: "Hawar pelepah (Sheath Blight)",
    4: "Tungro",
    5: "Bercak cokelat sempit (Narrow Brown Leaf Spot)",
    7: "Blas (Leaf Blast)",
}
# model index 0..6 -> label_id
INDEX_TO_LABEL_ID = {i: lid for i, lid in enumerate(LABEL_IDS)}
LABEL_ID_TO_INDEX = {lid: i for i, lid in enumerate(LABEL_IDS)}


@dataclass
class Config:
    seed: int = 42
    data_dir: Path = ROOT / "dataset"
    train_dir: Path = ROOT / "dataset" / "train"
    val_dir: Path = ROOT / "dataset" / "val"
    test_dir: Path = ROOT / "dataset" / "test"
    model_dir: Path = ROOT / "models"
    report_dir: Path = ROOT / "reports"
    best_model_path: Path = ROOT / "models" / "best_model.pth"
    class_names_path: Path = ROOT / "models" / "class_names.json"
    log_csv_path: Path = ROOT / "reports" / "training_log.csv"

    backbone: str = "mobilenet_v3_small"
    pretrained: bool = True
    num_classes: int = 7
    image_size: int = 224
    batch_size: int = 16
    num_workers: int = 0  # Windows/CPU safe default
    epochs_phase1: int = 10
    epochs_phase2: int = 20
    lr_head: float = 1e-3
    lr_backbone: float = 1e-4
    weight_decay: float = 1e-4
    label_smoothing: float = 0.1
    early_stopping_patience: int = 7
    scheduler_patience: int = 3
    scheduler_factor: float = 0.5
    confidence_threshold: float = 0.70  # calibrated on val; default fallback
    unknown_label: str = "Tidak yakin / gambar tidak sesuai"
    ood_enabled: bool = True
    ood_calibration_path: Path = ROOT / "models" / "ood_calibration.json"
    mixed_precision: bool = False  # CPU-only decision
    device: str = "cpu"

    imagenet_mean: tuple = (0.485, 0.456, 0.406)
    imagenet_std: tuple = (0.229, 0.224, 0.225)

    def ensure_dirs(self) -> None:
        self.model_dir.mkdir(parents=True, exist_ok=True)
        self.report_dir.mkdir(parents=True, exist_ok=True)

    def to_dict(self) -> dict:
        d = asdict(self)
        for k, v in d.items():
            if isinstance(v, Path):
                d[k] = str(v)
        return d


def get_device(cfg: Config) -> torch.device:
    if cfg.device == "cuda" and torch.cuda.is_available() and not cfg.mixed_precision is False:
        return torch.device("cuda")
    # project decision: CPU-only, mixed precision off
    return torch.device("cpu")
