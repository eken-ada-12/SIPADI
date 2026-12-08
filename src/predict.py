import argparse
import json
from pathlib import Path

try:
    import cv2
    import numpy as np

    _HAS_CV2 = True
except Exception:
    cv2 = None
    np = None
    _HAS_CV2 = False

import torch
import torch.nn as nn
from PIL import Image
from torchvision import models, transforms


ROOT_DIR = Path(__file__).resolve().parent.parent
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
DEFAULT_MODEL_PATH = ARTIFACTS_DIR / "sipadi_efficientnet_b0_best.pt"
FALLBACK_MODEL_PATH = ARTIFACTS_DIR / "sipadi_efficientnet_b0.pt"
DEFAULT_LABELS_PATH = ARTIFACTS_DIR / "labels.json"

_MODEL = None
_CONFIG = None


def _resolve_device():
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


def _load_labels():
    if DEFAULT_LABELS_PATH.exists():
        with open(DEFAULT_LABELS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f)
        classes = data.get("classes")
        if classes:
            return data
    return None


def _build_model(model_name, num_classes, dropout=0.3):
    model_name = (model_name or "efficientnet_b0").lower()
    if model_name == "efficientnet_b0":
        model = models.efficientnet_b0(weights=None)
        in_features = model.classifier[1].in_features
        model.classifier = nn.Sequential(nn.Dropout(p=dropout), nn.Linear(in_features, num_classes))
    elif model_name == "mobilenet_v2":
        model = models.mobilenet_v2(weights=None)
        in_features = model.classifier[1].in_features
        model.classifier = nn.Sequential(nn.Dropout(p=dropout), nn.Linear(in_features, num_classes))
    else:
        raise ValueError(f"MODEL_NAME tidak didukung: {model_name}")
    return model


def _get_model_path(model_path=None):
    if model_path:
        p = Path(model_path)
        if not p.is_absolute():
            p = (ROOT_DIR / p).resolve()
        return p
    if DEFAULT_MODEL_PATH.exists():
        return DEFAULT_MODEL_PATH
    if FALLBACK_MODEL_PATH.exists():
        return FALLBACK_MODEL_PATH
    raise FileNotFoundError(
        f"Model .pt tidak ditemukan. Cek {DEFAULT_MODEL_PATH} atau {FALLBACK_MODEL_PATH}"
    )


def load_model(model_path=None, device=None):
    global _MODEL, _CONFIG
    device = device or _resolve_device()
    model_path = _get_model_path(model_path)

    ckpt = torch.load(model_path, map_location=device)
    labels_data = _load_labels() or {}

    classes = ckpt.get("classes") or labels_data.get("classes")
    if not classes:
        raise ValueError("Daftar kelas tidak ditemukan di checkpoint maupun labels.json")

    model_name = ckpt.get("model_name", "efficientnet_b0")
    image_size = int(ckpt.get("image_size", 224))
    confidence_threshold = float(
        ckpt.get("confidence_threshold", labels_data.get("confidence_threshold", 0.6))
    )

    model = _build_model(model_name, num_classes=len(classes), dropout=0.3)
    state_dict = ckpt.get("model_state_dict", ckpt)
    model.load_state_dict(state_dict)
    model.to(device)
    model.eval()

    _MODEL = model
    _CONFIG = {
        "device": device,
        "model_path": str(model_path),
        "model_name": model_name,
        "classes": classes,
        "image_size": image_size,
        "confidence_threshold": confidence_threshold,
        "idx_to_class": {i: c for i, c in enumerate(classes)},
    }
    return _MODEL, _CONFIG


def _ensure_model(model_path=None):
    global _MODEL, _CONFIG
    if _MODEL is None or _CONFIG is None:
        load_model(model_path=model_path)
    return _MODEL, _CONFIG


def _build_transform(image_size):
    return transforms.Compose([
        transforms.Resize((image_size + 32, image_size + 32)),
        transforms.CenterCrop(image_size),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])


def _find_target_layer(model, model_name):
    model_name = (model_name or "").lower()
    if "efficientnet" in model_name:
        return model.features[-1]
    if "mobilenet" in model_name:
        return model.features[-1]
    # fallback: last Conv2d
    for m in reversed(list(model.modules())):
        if isinstance(m, nn.Conv2d):
            return m
    raise ValueError("Target layer untuk Grad-CAM tidak ditemukan")


def _generate_gradcam(model, x, target_idx, target_layer):
    activations = {}
    gradients = {}

    def fwd_hook(_, __, output):
        activations["value"] = output
        if output.requires_grad:
            output.register_hook(lambda grad: gradients.__setitem__("value", grad))

    handle = target_layer.register_forward_hook(fwd_hook)
    try:
        model.zero_grad(set_to_none=True)
        logits = model(x)
        score = logits[:, target_idx].sum()
        score.backward()
    finally:
        handle.remove()

    act = activations.get("value")
    grad = gradients.get("value")
    if act is None or grad is None:
        return None

    weights = grad.mean(dim=(2, 3), keepdim=True)
    cam = (weights * act).sum(dim=1, keepdim=True)
    cam = torch.relu(cam)
    cam = cam.squeeze(0).squeeze(0)
    cam = cam - cam.min()
    cam = cam / (cam.max() + 1e-8)
    return cam.detach().cpu().numpy()


def _overlay_heatmap(image_rgb, cam, alpha=0.45):
    h, w = image_rgb.shape[:2]
    cam_resized = cv2.resize(cam, (w, h))
    heatmap = cv2.applyColorMap(np.uint8(255 * cam_resized), cv2.COLORMAP_JET)
    heatmap = cv2.cvtColor(heatmap, cv2.COLOR_BGR2RGB)
    overlay = (heatmap.astype(np.float32) * alpha + image_rgb.astype(np.float32) * (1 - alpha))
    return np.clip(overlay, 0, 255).astype(np.uint8), cam_resized


def _mark_suspect_regions(image_rgb, cam_resized, kelas, threshold=0.55):
    marked = image_rgb.copy()
    is_blas = "gejala_blas" in (kelas or "")
    if not is_blas:
        return marked, []

    mask = (cam_resized >= threshold).astype(np.uint8)
    # clean mask
    kernel = np.ones((5, 5), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    h, w = marked.shape[:2]
    min_area = max(400, int(h * w * 0.002))
    boxes = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < min_area:
            continue
        x, y, bw, bh = cv2.boundingRect(cnt)
        boxes.append({"x": int(x), "y": int(y), "w": int(bw), "h": int(bh), "area": int(area)})

    # fallback: if no contour, mark top hotspot
    if not boxes:
        ys, xs = np.where(cam_resized >= max(threshold, float(cam_resized.max()) * 0.9))
        if len(xs) and len(ys):
            cx, cy = int(xs.mean()), int(ys.mean())
            bw, bh = max(40, w // 6), max(40, h // 6)
            x = max(0, cx - bw // 2)
            y = max(0, cy - bh // 2)
            bw = min(bw, w - x)
            bh = min(bh, h - y)
            boxes.append({"x": x, "y": y, "w": bw, "h": bh, "area": int(bw * bh)})

    # draw top regions
    boxes = sorted(boxes, key=lambda b: b["area"], reverse=True)[:5]
    overlay = marked.copy()
    for b in boxes:
        x, y, bw, bh = b["x"], b["y"], b["w"], b["h"]
        cv2.rectangle(overlay, (x, y), (x + bw, y + bh), (255, 80, 80), -1)
        cv2.rectangle(marked, (x, y), (x + bw, y + bh), (220, 38, 38), 2)
        cv2.putText(marked, "Area terindikasi", (x, max(18, y - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (220, 38, 38), 1, cv2.LINE_AA)
    marked = cv2.addWeighted(overlay, 0.18, marked, 0.82, 0)
    return marked, boxes


def buat_marked_image(image_path, kelas, model=None, config=None, output_path=None, model_path=None):
    if model is None or config is None:
        model, config = _ensure_model(model_path=model_path)

    img_path = Path(image_path)
    if not img_path.is_absolute():
        img_path = (ROOT_DIR / img_path).resolve()
    image = Image.open(img_path).convert("RGB")

    # Jika cv2/numpy tidak tersedia, jangan gagalkan prediksi; kembalikan gambar asli.
    if not _HAS_CV2:
        return str(img_path), []

    image_rgb = np.array(image)

    tfm = _build_transform(config["image_size"])
    x = tfm(image).unsqueeze(0).to(config["device"])

    # default: no mark
    out_rgb = image_rgb
    boxes = []

    try:
        target_idx = config["classes"].index(kelas) if kelas in config["classes"] else 0
        target_layer = _find_target_layer(model, config.get("model_name", "efficientnet_b0"))
        cam = _generate_gradcam(model, x, target_idx, target_layer)
        if cam is not None:
            _, cam_resized = _overlay_heatmap(image_rgb, cam)
            out_rgb, boxes = _mark_suspect_regions(image_rgb, cam_resized, kelas)
    except Exception:
        # jika CAM gagal, kembalikan gambar asli
        out_rgb = image_rgb
        boxes = []

    if output_path is None:
        output_path = img_path.with_name(img_path.stem + "_marked" + img_path.suffix)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(out_rgb).save(output_path)
    return str(output_path), boxes


def prediksi(path_gambar, model_path=None, return_all=False, make_marked=False):
    """Prediksi kelas gambar.

    Args:
        path_gambar: path ke file gambar.
        model_path: opsional path model .pt.
        return_all: jika True, kembalikan dict detail.
        make_marked: jika True, buat gambar dengan area terindikasi ditandai.

    Returns:
        Jika return_all=False: (kelas, confidence)
        Jika return_all=True: dict dengan label, confidence, probs, dll.
    """
    model, config = _ensure_model(model_path=model_path)

    img_path = Path(path_gambar)
    if not img_path.is_absolute():
        img_path = (ROOT_DIR / img_path).resolve()
    if not img_path.exists():
        raise FileNotFoundError(f"File gambar tidak ditemukan: {img_path}")

    try:
        image = Image.open(img_path)
        image.load()
        image = image.convert("RGB")
    except Exception as e:
        raise ValueError(f"File bukan gambar yang didukung atau rusak: {e}") from e
    tfm = _build_transform(config["image_size"])
    x = tfm(image).unsqueeze(0).to(config["device"])

    with torch.no_grad():
        probs = torch.softmax(model(x), dim=1)[0]

    conf, idx = torch.max(probs, dim=0)
    kelas = config["classes"][idx.item()]
    confidence = float(conf.item())

    marked_path = None
    marked_boxes = []
    if make_marked:
        marked_path, marked_boxes = buat_marked_image(
            img_path, kelas, model=model, config=config, model_path=model_path
        )

    if return_all:
        return {
            "path_gambar": str(img_path),
            "kelas": kelas,
            "confidence": confidence,
            "is_uncertain": confidence < config["confidence_threshold"],
            "confidence_threshold": config["confidence_threshold"],
            "probs": {config["classes"][i]: float(probs[i].item()) for i in range(len(config["classes"]))},
            "model_path": config["model_path"],
            "marked_path": marked_path,
            "marked_boxes": marked_boxes,
        }
    return kelas, confidence


def main():
    parser = argparse.ArgumentParser(description="Prediksi penyakit blas padi dari gambar.")
    parser.add_argument("path_gambar", help="Path ke file gambar")
    parser.add_argument("--model", default=None, help="Path model .pt (opsional)")
    parser.add_argument("--json", action="store_true", help="Output JSON detail")
    args = parser.parse_args()

    result = prediksi(args.path_gambar, model_path=args.model, return_all=True, make_marked=True)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"File      : {result['path_gambar']}")
    print(f"Kelas     : {result['kelas']}")
    print(f"Confidence: {result['confidence']:.4f}")
    print(f"Uncertain : {result['is_uncertain']} (threshold {result['confidence_threshold']})")
    if result.get("marked_path"):
        print(f"Marked    : {result['marked_path']}")
    print("Probs:")
    for k, v in sorted(result["probs"].items(), key=lambda kv: kv[1], reverse=True):
        print(f"  - {k}: {v:.4f}")


if __name__ == "__main__":
    main()
