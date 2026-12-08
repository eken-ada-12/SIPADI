from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

import numpy as np
from PIL import Image

# Defaults are conservative fallbacks used when no calibration file exists.
# They are NOT tuned for a specific model; run ml.calibrate_ood to refresh them.
DEFAULT_CALIBRATION: Dict[str, Any] = {
    "version": 1,
    "energy_min": 2.0,
    "entropy_max": 1.7,
    "maxprob_min": 0.25,
    "sharpness_min": 15.0,
    "brightness_min": 25.0,
    "brightness_max": 245.0,
    "green_fraction_min": 0.02,
}

_CALIBRATION_KEYS = set(DEFAULT_CALIBRATION) - {"version"}


def load_calibration(path: str | Path | None) -> Dict[str, Any]:
    calib = dict(DEFAULT_CALIBRATION)
    if not path:
        return calib
    p = Path(path)
    if not p.exists():
        return calib
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except Exception:
        return calib
    for key in _CALIBRATION_KEYS:
        if key in data:
            try:
                calib[key] = float(data[key])
            except (TypeError, ValueError):
                pass
    if "version" in data:
        calib["version"] = data["version"]
    calib["source"] = str(p)
    return calib


def softmax_scores(logits) -> Dict[str, float]:
    import torch

    if not torch.is_tensor(logits):
        logits = torch.as_tensor(logits, dtype=torch.float32)
    logits = logits.reshape(-1).float()
    log_probs = torch.log_softmax(logits, dim=0)
    probs = log_probs.exp()
    energy = float(torch.logsumexp(logits, dim=0))
    entropy = float(-(probs * log_probs).sum())
    max_prob = float(probs.max()) if probs.numel() else 0.0
    k = min(2, probs.numel())
    top2 = torch.topk(probs, k=k).values
    margin = float(top2[0] - top2[1]) if k > 1 else float(top2[0]) if k else 0.0
    return {
        "energy": energy,
        "entropy": entropy,
        "max_prob": max_prob,
        "margin": margin,
    }


def image_quality_metrics(image: Image.Image, max_side: int = 512) -> Dict[str, float]:
    """Compute cheap, resolution-normalised quality metrics from a PIL image.

    - sharpness: variance of a 4-neighbour Laplacian on grayscale (higher = sharper)
    - brightness: mean grayscale value (0-255)
    - green_fraction: fraction of pixels with excess-green index > 20
    """
    im = image.convert("RGB")
    gray = im.convert("L")
    w, h = gray.size
    if w > max_side or h > max_side:
        scale = max_side / float(max(w, h))
        gray = gray.resize(
            (max(1, int(round(w * scale))), max(1, int(round(h * scale)))),
            Image.BILINEAR,
        )

    arr = np.asarray(gray, dtype=np.float64)
    if arr.ndim == 2 and arr.shape[0] >= 3 and arr.shape[1] >= 3:
        lap = (
            -4.0 * arr[1:-1, 1:-1]
            + arr[:-2, 1:-1]
            + arr[2:, 1:-1]
            + arr[1:-1, :-2]
            + arr[1:-1, 2:]
        )
        sharpness = float(lap.var())
    else:
        sharpness = 0.0
    brightness = float(arr.mean()) if arr.size else 0.0

    rgb = np.asarray(im, dtype=np.float64)
    if rgb.ndim == 3 and rgb.shape[2] >= 3:
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        excess_green = 2.0 * g - r - b
        green_fraction = float((excess_green > 20.0).mean())
    else:
        green_fraction = 0.0

    return {
        "sharpness": sharpness,
        "brightness": brightness,
        "green_fraction": green_fraction,
    }


def assess_ood(
    scores: Dict[str, float],
    quality: Dict[str, float],
    calibration: Dict[str, Any],
    enabled: bool = True,
) -> Dict[str, Any]:
    if not enabled:
        return {"is_ood": False, "reasons": [], "scores": scores, "quality": quality}

    c = {**DEFAULT_CALIBRATION, **(calibration or {})}
    reasons: List[str] = []

    if scores.get("energy", 0.0) < c["energy_min"]:
        reasons.append("Pola gambar berada di luar yang dikenali model.")

    uncertain = (
        scores.get("entropy", 0.0) > c["entropy_max"]
        or scores.get("max_prob", 1.0) < c["maxprob_min"]
    )
    if uncertain:
        reasons.append("Model tidak yakin dengan isi gambar.")

    if quality.get("sharpness", 0.0) < c["sharpness_min"]:
        reasons.append("Gambar tampak buram atau tidak fokus.")
    if quality.get("brightness", 0.0) < c["brightness_min"]:
        reasons.append("Gambar terlalu gelap.")
    if quality.get("brightness", 0.0) > c["brightness_max"]:
        reasons.append("Gambar terlalu terang.")
    if quality.get("green_fraction", 0.0) < c["green_fraction_min"]:
        reasons.append("Warna objek tidak khas daun padi.")

    unique: List[str] = []
    for r in reasons:
        if r not in unique:
            unique.append(r)

    return {
        "is_ood": bool(unique),
        "reasons": unique,
        "scores": scores,
        "quality": quality,
    }
