from __future__ import annotations

import hashlib
import io
import uuid
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from PIL import Image, ImageOps

ALLOWED_FORMATS = {"JPEG", "PNG", "WEBP"}
ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp"}
FORMAT_EXT = {"JPEG": ".jpg", "PNG": ".png", "WEBP": ".webp"}


def get_thresholds():
    high = float(getattr(settings, "SIPADI_CONF_HIGH", 0.75))
    low = float(getattr(settings, "SIPADI_CONF_LOW", 0.50))
    return high, low


def status_from_confidence(confidence: float) -> str:
    high, low = get_thresholds()
    c = float(confidence)
    if c >= high:
        return "normal"
    if c >= low:
        return "kemungkinan"
    return "tidak_yakin"


def status_from_result(result: dict) -> str:
    """Status ditentukan dari confidence DAN gerbang OOD/kualitas gambar.

    OOD (non-padi/buram/tidak dikenali) selalu menurunkan status ke "tidak_yakin",
    berapa pun confidence modelnya.
    """
    if result.get("ood_reasons") or result.get("is_ood"):
        return "tidak_yakin"
    return status_from_confidence(float(result.get("confidence", 0.0)))


def status_label(status: str) -> str:
    return {
        "normal": "Hasil normal",
        "kemungkinan": "Kemungkinan",
        "tidak_yakin": "Tidak yakin",
    }.get(status, status)


def result_status_label(pred) -> str:
    meta = pred.analysis_meta or {}
    if meta.get("needs_retake"):
        return "Perlu foto ulang"
    if meta.get("inconsistent"):
        return "Hasil tidak konsisten"
    return status_label(pred.status)


def file_sha256(uploaded_file) -> str:
    h = hashlib.sha256()
    uploaded_file.seek(0)
    for chunk in uploaded_file.chunks():
        h.update(chunk)
    uploaded_file.seek(0)
    return h.hexdigest()


def validate_and_clean_upload(uploaded_file):
    max_bytes = int(getattr(settings, "SIPADI_MAX_UPLOAD_BYTES", 5 * 1024 * 1024))
    max_pixels = int(getattr(settings, "SIPADI_MAX_IMAGE_PIXELS", 20_000_000))
    if uploaded_file.size > max_bytes:
        raise ValidationError(f"Ukuran file terlalu besar. Maksimal {max_bytes // (1024*1024)} MB.")

    ctype = (getattr(uploaded_file, "content_type", "") or "").lower()
    if ctype and ctype not in ALLOWED_CONTENT_TYPES:
        # allow empty/missing ctype? safer to reject unknown
        raise ValidationError("Format file tidak didukung. Gunakan JPG, PNG, atau WebP.")

    pos = uploaded_file.tell()
    try:
        header = uploaded_file.read(32)
        uploaded_file.seek(0)
        img = Image.open(uploaded_file)
        img.verify()
    except Exception:
        raise ValidationError("File bukan gambar yang valid atau rusak.")
    finally:
        try:
            uploaded_file.seek(pos)
        except Exception:
            pass

    # reopen for processing
    uploaded_file.seek(0)
    try:
        img = Image.open(uploaded_file)
        img.load()
    except Exception:
        raise ValidationError("Gambar tidak dapat dibaca.")

    fmt = (img.format or "").upper()
    if fmt not in ALLOWED_FORMATS:
        raise ValidationError("Format gambar tidak didukung. Gunakan JPG, PNG, atau WebP.")

    w, h = img.size
    if w * h > max_pixels:
        raise ValidationError("Resolusi gambar terlalu besar.")
    if w < 32 or h < 32:
        raise ValidationError("Gambar terlalu kecil. Gunakan foto yang lebih jelas.")

    # clean EXIF/metadata by rebuilding image
    img = ImageOps.exif_transpose(img)
    if fmt == "JPEG":
        img = img.convert("RGB")
    elif fmt in {"PNG", "WEBP"}:
        # preserve alpha if present by converting appropriately
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
    else:
        img = img.convert("RGB")

    out = io.BytesIO()
    save_kwargs = {}
    if fmt == "JPEG":
        save_kwargs = {"format": "JPEG", "quality": 95, "optimize": True}
    elif fmt == "PNG":
        save_kwargs = {"format": "PNG", "optimize": True}
    elif fmt == "WEBP":
        save_kwargs = {"format": "WEBP", "quality": 95, "method": 6}
    img.save(out, **save_kwargs)
    out.seek(0)
    ext = FORMAT_EXT[fmt]
    filename = f"{uuid.uuid4().hex}{ext}"
    return out, filename, fmt


def ensure_session_key(request):
    if not request.session.session_key:
        request.session.save()
    return request.session.session_key


def user_owns_prediction(request, pred) -> bool:
    if request.user.is_authenticated:
        return pred.user_id == request.user.id or request.user.is_staff
    sk = request.session.session_key
    return bool(sk) and pred.session_key == sk
