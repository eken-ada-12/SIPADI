from __future__ import annotations

from typing import Any, Dict, List

from .config import INDEX_TO_LABEL_ID, LABEL_IDS, LABEL_NAMES


def _normalise(probabilities: List[float]) -> List[float]:
    values = [max(0.0, float(p)) for p in probabilities]
    total = sum(values)
    if total <= 0:
        return [0.0 for _ in LABEL_IDS]
    return [p / total for p in values]


def _top_items(probabilities: List[float], top_k: int = 3) -> List[Dict[str, Any]]:
    order = sorted(range(len(probabilities)), key=lambda i: probabilities[i], reverse=True)[:top_k]
    return [
        {
            "index": int(i),
            "label_id": int(INDEX_TO_LABEL_ID[i]),
            "name": LABEL_NAMES[INDEX_TO_LABEL_ID[i]],
            "confidence": float(probabilities[i]),
        }
        for i in order
    ]


def _is_used(result: Dict[str, Any]) -> bool:
    if "is_used" in result:
        return bool(result["is_used"])
    return not (result.get("is_ood") or result.get("ood_reasons"))


def _photo_probabilities(result: Dict[str, Any]) -> List[float]:
    values = result.get("probabilities") or []
    if len(values) != len(LABEL_IDS):
        return []
    return _normalise(values)


def combine_photo_results(
    results: List[Dict[str, Any]],
    high: float = 0.75,
    low: float = 0.50,
) -> Dict[str, Any]:
    valid = [(index, result) for index, result in enumerate(results, start=1) if _is_used(result)]
    invalid_reasons = []
    for index, result in enumerate(results, start=1):
        if _is_used(result):
            continue
        reasons = result.get("ood_reasons") or ["Foto tidak dipakai."]
        invalid_reasons.append(f"Foto {index}: " + " ".join(str(r) for r in reasons))

    if len(valid) < 2:
        reasons = invalid_reasons + [
            "Minimal 2 foto valid diperlukan. Ambil ulang foto yang bermasalah."
        ]
        return {
            "status": "tidak_yakin",
            "confidence": 0.0,
            "label_id": None,
            "top_k": [],
            "probabilities": [],
            "reasons": reasons,
            "meta": {
                "needs_retake": True,
                "inconsistent": False,
                "valid_count": len(valid),
                "photo_count": len(results),
                "weights": [],
            },
        }

    usable = [result for _, result in valid]
    normalised = [_photo_probabilities(result) for result in usable]
    if any(not probs for probs in normalised):
        reasons = invalid_reasons + [
            "Probabilitas per foto tidak lengkap; hasil gabungan tidak dapat dihitung."
        ]
        return {
            "status": "tidak_yakin",
            "confidence": 0.0,
            "label_id": None,
            "top_k": [],
            "probabilities": [],
            "reasons": reasons,
            "meta": {
                "needs_retake": True,
                "inconsistent": False,
                "valid_count": len(valid),
                "photo_count": len(results),
                "weights": [],
            },
        }

    weights = [1.0 for _ in normalised]
    weight_total = sum(weights)
    combined = [
        sum(probs[i] * weight for probs, weight in zip(normalised, weights)) / weight_total
        for i in range(len(LABEL_IDS))
    ]
    combined = _normalise(combined)
    top_items = _top_items(combined)
    confidence = float(top_items[0]["confidence"]) if top_items else 0.0
    label_id = top_items[0]["label_id"] if top_items else None

    above_low = []
    for probs in normalised:
        photo_top = _top_items(probs, top_k=1)[0]
        if float(photo_top["confidence"]) > low:
            above_low.append(photo_top["label_id"])
    inconsistent = len(set(above_low)) > 1

    if confidence >= high:
        status = "normal"
    elif confidence >= low:
        status = "kemungkinan"
    else:
        status = "tidak_yakin"

    reasons = list(invalid_reasons)
    if inconsistent:
        status = "tidak_yakin"
        label_id = None
        reasons.append(
            "Label teratas antar foto valid berbeda dan masing-masing di atas ambang 0,50. "
            "Hasil ditandai tidak konsisten."
        )
    elif status == "tidak_yakin":
        label_id = None
        reasons.append("Probabilitas gabungan berada di bawah ambang keyakinan.")

    return {
        "status": status,
        "confidence": confidence,
        "label_id": label_id,
        "top_k": top_items,
        "probabilities": combined,
        "reasons": reasons,
        "meta": {
            "needs_retake": False,
            "inconsistent": inconsistent,
            "valid_count": len(valid),
            "photo_count": len(results),
            "weights": weights,
        },
    }
