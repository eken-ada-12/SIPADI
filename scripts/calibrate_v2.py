from __future__ import annotations

import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
import sys
sys.path.insert(0, str(ROOT))

from ml.config import Config as BaseConfig
from ml import calibrate_ood as cal_mod


def make_config() -> BaseConfig:
    cfg = BaseConfig()
    cfg.data_dir = ROOT / "dataset_v2"
    cfg.train_dir = cfg.data_dir / "train"
    cfg.val_dir = cfg.data_dir / "val"
    cfg.test_dir = cfg.data_dir / "test"
    cfg.model_dir = ROOT / "models" / "v2"
    cfg.report_dir = ROOT / "reports" / "v2" / "training"
    cfg.class_names_path = cfg.model_dir / "class_names.json"
    cfg.best_model_path = cfg.model_dir / "best_model.pth"
    cfg.ood_calibration_path = cfg.model_dir / "ood_calibration.json"
    return cfg


def main() -> None:
    ap = argparse.ArgumentParser(description="Calibrate OOD gate for the v2 model on dataset_v2 val.")
    ap.add_argument("--model", default=str(ROOT / "models" / "v2" / "best_model.pth"))
    ap.add_argument("--split", default="val", choices=["train", "val", "test"])
    ap.add_argument("--low-percentile", type=float, default=2.5)
    ap.add_argument("--sharp-percentile", type=float, default=1.0)
    ap.add_argument("--output", default=str(ROOT / "models" / "v2" / "ood_calibration.json"))
    args = ap.parse_args()

    cal_mod.Config = make_config
    calib = cal_mod.calibrate(
        Path(args.model), args.split, args.low_percentile, args.sharp_percentile, Path(args.output)
    )
    summary = {k: calib[k] for k in [
        "energy_min", "entropy_max", "maxprob_min", "sharpness_min",
        "brightness_min", "brightness_max", "green_fraction_min",
    ]}
    import json
    print(json.dumps({"output": str(args.output), "n_images": calib["n_images"], "thresholds": summary}, indent=2))


if __name__ == "__main__":
    main()
