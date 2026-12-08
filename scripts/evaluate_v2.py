from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from ml.config import Config as BaseConfig
from ml import evaluate as evaluate_mod


def make_config_factory(out_dir: Path):
    def make_config() -> BaseConfig:
        cfg = BaseConfig()
        cfg.data_dir = ROOT / "dataset_v2"
        cfg.train_dir = cfg.data_dir / "train"
        cfg.val_dir = cfg.data_dir / "val"
        cfg.test_dir = cfg.data_dir / "test"
        cfg.model_dir = ROOT / "models" / "v2"
        cfg.report_dir = out_dir
        cfg.class_names_path = cfg.model_dir / "class_names.json"
        cfg.best_model_path = cfg.model_dir / "best_model.pth"
        cfg.ood_calibration_path = cfg.model_dir / "ood_calibration.json"
        return cfg
    return make_config


def main() -> None:
    ap = argparse.ArgumentParser(description="Evaluate a v2 seed checkpoint on dataset_v2.")
    ap.add_argument("--model", required=True)
    ap.add_argument("--split", required=True, choices=["val", "test"])
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--bootstrap", type=int, default=1000)
    args = ap.parse_args()

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out_md = out_dir / f"eval_{args.split}.md"

    sys.argv = [
        "evaluate_v2",
        "--model", args.model,
        "--split", args.split,
        "--seed", str(args.seed),
        "--bootstrap", str(args.bootstrap),
        "--output-md", str(out_md),
    ]
    evaluate_mod.Config = make_config_factory(out_dir)
    evaluate_mod.main()


if __name__ == "__main__":
    main()
