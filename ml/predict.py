from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Dict, Any, List
from PIL import Image
import torch
from torchvision import transforms

from .config import Config, INDEX_TO_LABEL_ID, LABEL_NAMES, get_device
from .model import build_model
from .ood import assess_ood, image_quality_metrics, load_calibration, softmax_scores


class Predictor:
    def __init__(
        self,
        model_path: str | Path | None = None,
        cfg: Config | None = None,
        threshold: float | None = None,
        ood_enabled: bool | None = None,
        calibration_path: str | Path | None = None,
    ):
        self.cfg = cfg or Config()
        self.device = get_device(self.cfg)
        self.model_path = Path(model_path) if model_path else self.cfg.best_model_path
        self.ckpt = torch.load(self.model_path, map_location=self.device, weights_only=False)
        self.model = build_model(self.cfg).to(self.device)
        self.model.load_state_dict(self.ckpt["model_state_dict"])
        self.model.eval()
        self.threshold = self.cfg.confidence_threshold if threshold is None else float(threshold)
        self.ood_enabled = self.cfg.ood_enabled if ood_enabled is None else bool(ood_enabled)
        calib = calibration_path if calibration_path is not None else self.cfg.ood_calibration_path
        self.ood_calibration = load_calibration(calib)
        # if checkpoint contains calibrated threshold, prefer explicit arg > cfg; keep config fallback
        self.tf = transforms.Compose([
            transforms.Resize((self.cfg.image_size, self.cfg.image_size)),
            transforms.ToTensor(),
            transforms.Normalize(self.cfg.imagenet_mean, self.cfg.imagenet_std),
        ])

    @torch.no_grad()
    def predict(self, image_path: str | Path, top_k: int = 3) -> Dict[str, Any]:
        p = Path(image_path)
        with Image.open(p) as im:
            im = im.convert("RGB")
        x = self.tf(im).unsqueeze(0).to(self.device)
        logits = self.model(x)
        prob = torch.softmax(logits, dim=1)[0].cpu()
        conf, idx = torch.max(prob, dim=0)
        k = min(top_k, prob.numel())
        top_idx = torch.topk(prob, k=k).indices.tolist()
        top = []
        for i in top_idx:
            lid = INDEX_TO_LABEL_ID[int(i)]
            top.append({"index": int(i), "label_id": lid, "name": LABEL_NAMES[lid], "confidence": float(prob[i])})
        pred_idx = int(idx)
        pred_lid = INDEX_TO_LABEL_ID[pred_idx]

        scores = softmax_scores(logits[0])
        quality = image_quality_metrics(im)
        ood = assess_ood(scores, quality, self.ood_calibration, enabled=self.ood_enabled)

        below_threshold = float(conf) < self.threshold
        is_unknown = below_threshold or ood["is_ood"]
        reasons = list(ood["reasons"])
        if below_threshold and not reasons:
            reasons = ["Confidence model di bawah ambang yang ditetapkan."]

        return {
            "path": str(p),
            "label": self.cfg.unknown_label if is_unknown else LABEL_NAMES[pred_lid],
            "label_id": None if is_unknown else pred_lid,
            "index": None if is_unknown else pred_idx,
            "confidence": float(conf),
            "probabilities": [float(v) for v in prob.tolist()],
            "is_unknown": is_unknown,
            "threshold": self.threshold,
            "top_k": top,
            "is_ood": ood["is_ood"],
            "ood_reasons": reasons,
            "ood_scores": scores,
            "quality_metrics": quality,
        }


_DEFAULT_PREDICTOR: Predictor | None = None


def get_predictor(model_path: str | Path | None = None, threshold: float | None = None) -> Predictor:
    global _DEFAULT_PREDICTOR
    if _DEFAULT_PREDICTOR is None or model_path is not None or threshold is not None:
        _DEFAULT_PREDICTOR = Predictor(model_path=model_path, threshold=threshold)
    return _DEFAULT_PREDICTOR


def predict(image_path: str | Path, top_k: int = 3, model_path: str | Path | None = None, threshold: float | None = None) -> Dict[str, Any]:
    return get_predictor(model_path=model_path, threshold=threshold).predict(image_path, top_k=top_k)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image")
    ap.add_argument("--model", default=None)
    ap.add_argument("--threshold", type=float, default=None)
    ap.add_argument("--top-k", type=int, default=3)
    args = ap.parse_args()
    res = predict(args.image, top_k=args.top_k, model_path=args.model, threshold=args.threshold)
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
