from __future__ import annotations

import hashlib
import logging
import threading
import time
from pathlib import Path
from typing import Any, Dict

from django.conf import settings

logger = logging.getLogger(__name__)

_lock = threading.Lock()
_predictor = None
_load_count = 0
_model_version = ""


def _compute_model_version(model_path: Path) -> str:
    try:
        h = hashlib.sha256()
        with model_path.open("rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                h.update(chunk)
        return f"{model_path.name}:{h.hexdigest()[:12]}"
    except Exception:
        return model_path.name


def get_model_info() -> Dict[str, Any]:
    return {"load_count": _load_count, "model_version": _model_version}


def get_predictor():
    global _predictor, _load_count, _model_version
    if _predictor is not None:
        return _predictor
    with _lock:
        if _predictor is not None:
            return _predictor
        # lazy import to avoid side effects at Django import/migrate time
        import torch
        torch.set_num_threads(getattr(settings, "SIPADI_TORCH_THREADS", 2))

        from ml.predict import Predictor

        model_path = Path(getattr(settings, "SIPADI_MODEL_PATH", settings.BASE_DIR / "models" / "best_model.pth"))
        if not model_path.is_absolute():
            model_path = (settings.BASE_DIR / model_path).resolve()
        threshold = float(getattr(settings, "SIPADI_CONF_LOW", 0.50))
        ood_enabled = bool(getattr(settings, "SIPADI_OOD_ENABLED", True))
        calibration_path = Path(getattr(settings, "SIPADI_OOD_CALIBRATION_PATH", model_path.parent / "ood_calibration.json"))
        if not calibration_path.is_absolute():
            calibration_path = (settings.BASE_DIR / calibration_path).resolve()
        predictor = Predictor(
            model_path=model_path,
            threshold=threshold,
            ood_enabled=ood_enabled,
            calibration_path=calibration_path,
        )
        _predictor = predictor
        _load_count += 1
        _model_version = _compute_model_version(model_path)
        logger.info("SIPADI ML model loaded count=%s version=%s path=%s", _load_count, _model_version, model_path)
        return _predictor


def predict_image(image_path: str | Path, top_k: int = 3) -> Dict[str, Any]:
    predictor = get_predictor()
    t0 = time.perf_counter()
    result = predictor.predict(image_path, top_k=top_k)
    inference_ms = (time.perf_counter() - t0) * 1000.0
    result["inference_ms"] = round(inference_ms, 2)
    result["model_version"] = _model_version
    return result
