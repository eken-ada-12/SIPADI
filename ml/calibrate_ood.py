from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from PIL import Image

from .config import Config
from .dataset import RiceDataset, build_transforms
from .ood import DEFAULT_CALIBRATION, image_quality_metrics, softmax_scores
from .predict import Predictor


def _collect(predictor: Predictor, data_dir: Path):
    cfg = predictor.cfg
    _train_tf, eval_tf = build_transforms(cfg)
    ds = RiceDataset(data_dir, eval_tf)
    metrics = {k: [] for k in ["energy", "entropy", "max_prob", "margin", "sharpness", "brightness", "green_fraction"]}
    import torch

    for i in range(len(ds)):
        path = ds.samples[i][0]
        with Image.open(path) as im:
            im = im.convert("RGB")
        x = eval_tf(im).unsqueeze(0).to(predictor.device)
        with torch.no_grad():
            logits = predictor.model(x)
        scores = softmax_scores(logits[0])
        quality = image_quality_metrics(im)
        for k, v in {**scores, **quality}.items():
            metrics[k].append(float(v))
    return {k: np.asarray(v, dtype=np.float64) for k, v in metrics.items()}


def _pct(arr: np.ndarray, q: float) -> float:
    return float(np.percentile(arr, q))


def calibrate(model_path: str | Path, split: str, low_pct: float, sharp_pct: float, output: Path) -> dict:
    cfg = Config()
    predictor = Predictor(model_path=model_path, cfg=cfg, ood_enabled=False)
    data_dir = Path(cfg.data_dir) / split
    if not data_dir.exists():
        raise SystemExit(f"Split directory not found: {data_dir}")
    m = _collect(predictor, data_dir)
    n = len(m["energy"])
    if n == 0:
        raise SystemExit(f"No images found in {data_dir}")

    calib = {
        "version": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "model": Path(model_path).name,
        "split": split,
        "n_images": n,
        "percentiles": {"stat_low": low_pct, "stat_high": 100.0 - low_pct, "sharpness_low": sharp_pct},
        "energy_min": _pct(m["energy"], low_pct),
        "entropy_max": _pct(m["entropy"], 100.0 - low_pct),
        "maxprob_min": _pct(m["max_prob"], low_pct),
        "sharpness_min": max(10.0, _pct(m["sharpness"], sharp_pct)),
        "brightness_min": DEFAULT_CALIBRATION["brightness_min"],
        "brightness_max": DEFAULT_CALIBRATION["brightness_max"],
        "green_fraction_min": max(
            DEFAULT_CALIBRATION["green_fraction_min"],
            0.5 * _pct(m["green_fraction"], 1.0),
        ),
        "stats": {
            key: {
                "min": float(m[key].min()),
                "p2_5": _pct(m[key], 2.5),
                "median": _pct(m[key], 50.0),
                "p97_5": _pct(m[key], 97.5),
                "max": float(m[key].max()),
            }
            for key in ["energy", "entropy", "max_prob", "sharpness", "brightness", "green_fraction"]
        },
    }

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(calib, indent=2, ensure_ascii=False), encoding="utf-8")
    return calib


def main():
    ap = argparse.ArgumentParser(description="Calibrate OOD/quality thresholds on an in-distribution split.")
    ap.add_argument("--model", default=str(Config().best_model_path))
    ap.add_argument("--split", default="val", choices=["train", "val", "test"])
    ap.add_argument("--low-percentile", type=float, default=2.5)
    ap.add_argument("--sharp-percentile", type=float, default=1.0)
    ap.add_argument("--output", default=str(Config().ood_calibration_path))
    args = ap.parse_args()

    calib = calibrate(Path(args.model), args.split, args.low_percentile, args.sharp_percentile, Path(args.output))
    summary = {k: calib[k] for k in [
        "energy_min", "entropy_max", "maxprob_min", "sharpness_min",
        "brightness_min", "brightness_max", "green_fraction_min",
    ]}
    print(json.dumps({"output": str(args.output), "n_images": calib["n_images"], "thresholds": summary}, indent=2))


if __name__ == "__main__":
    main()
