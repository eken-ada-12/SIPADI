from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ml.config import Config as BaseConfig
from ml import train as train_mod


def make_config() -> BaseConfig:
    cfg = BaseConfig()
    cfg.data_dir = ROOT / "dataset_v2"
    cfg.train_dir = cfg.data_dir / "train"
    cfg.val_dir = cfg.data_dir / "val"
    cfg.test_dir = cfg.data_dir / "test"
    cfg.model_dir = ROOT / "models" / "v2"
    cfg.report_dir = ROOT / "reports" / "v2" / "training"
    cfg.best_model_path = cfg.model_dir / "seed_best.pth"
    cfg.class_names_path = cfg.model_dir / "class_names.json"
    cfg.log_csv_path = cfg.report_dir / "train_log.csv"
    cfg.ood_calibration_path = cfg.model_dir / "ood_calibration.json"
    return cfg


def main() -> None:
    ap = argparse.ArgumentParser(description="Train MobileNetV3-Small on dataset_v2 into models/v2.")
    ap.add_argument("--seed", type=int, required=True)
    args = ap.parse_args()

    out_model = ROOT / "models" / "v2" / f"seed{args.seed}_best.pth"
    out_log = ROOT / "reports" / "v2" / "training" / f"train_seed{args.seed}.csv"

    sys.argv = [
        "retrain_v2",
        "--seed", str(args.seed),
        "--output-model", str(out_model),
        "--output-log", str(out_log),
    ]
    train_mod.Config = make_config
    train_mod.main()


if __name__ == "__main__":
    main()
