import logging
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import UmpanBalikForm
from .ml_loader import predict_image, get_model_info
from .models import Penyakit, Prediksi, UmpanBalik
from .services import (
    ensure_session_key,
    get_thresholds,
    status_from_result,
    status_label,
    user_owns_prediction,
    validate_and_clean_upload,
)

logger = logging.getLogger(__name__)


def _penyakit_map():
    return {p.label_id: p for p in Penyakit.objects.filter(label_id__in=[0, 1, 2, 3, 4, 5, 7])}


def home(request):
    context = {
        "features": [
            {"title": "Unggah Gambar", "desc": "Unggah foto daun padi untuk dianalisis."},
            {"title": "Identifikasi Awal AI", "desc": "Model AI membantu mengenali indikasi penyakit daun padi."},
            {"title": "Saran Tindak Lanjut", "desc": "Dapatkan informasi umum dan saran tindak lanjut yang aman."},
        ],
        "steps": [
            "Ambil foto daun padi yang jelas dan fokus pada gejala.",
            "Unggah gambar melalui sistem SIPADI.",
            "Lihat hasil identifikasi awal, top-3, dan saran umum.",
        ],
        "categories": [
            ("0", "Padi sehat"),
            ("1", "Hawar daun bakteri"),
            ("2", "Bercak cokelat"),
            ("3", "Hawar pelepah"),
            ("4", "Tungro"),
            ("5", "Bercak cokelat sempit"),
            ("7", "Blas (daun)"),
        ],
    }
    return render(request, "core/home.html", context)


def identifikasi(request):
    context = {
        "error": None,
        "max_mb": int(getattr(settings, "SIPADI_MAX_UPLOAD_BYTES", 5 * 1024 * 1024) // (1024 * 1024)),
    }
    if request.method == "POST":
        image = request.FILES.get("image")
        if not image:
            context["error"] = "Silakan pilih gambar terlebih dahulu."
            return render(request, "core/identifikasi.html", context)

        try:
            cleaned, filename, _fmt = validate_and_clean_upload(image)
        except ValidationError as e:
            context["error"] = e.messages[0] if e.messages else "Gambar tidak valid."
            return render(request, "core/identifikasi.html", context)

        ensure_session_key(request)
        pred_obj = Prediksi(
            user=request.user if request.user.is_authenticated else None,
            session_key=request.session.session_key or "",
            status="tidak_yakin",
            confidence=0.0,
            top_k=[],
            threshold_high=0.75,
            threshold_low=0.50,
        )

        try:
            pred_obj.gambar.save(filename, cleaned, save=True)
            result = predict_image(pred_obj.gambar.path, top_k=int(getattr(settings, "SIPADI_TOP_K", 3)))
            high, low = get_thresholds()
            status = status_from_result(result)
            label_id = None if status == "tidak_yakin" else result.get("label_id")
            pred_obj.label_id_hasil = label_id
            pred_obj.confidence = float(result["confidence"])
            pred_obj.top_k = result.get("top_k", [])
            pred_obj.status = status
            pred_obj.threshold_high = high
            pred_obj.threshold_low = low
            pred_obj.model_version = result.get("model_version", "")
            pred_obj.inference_ms = result.get("inference_ms")
            pred_obj.ood_reasons = result.get("ood_reasons", [])
            pred_obj.quality_metrics = result.get("quality_metrics", {})
            pred_obj.save()
            logger.info("SIPADI predict id=%s status=%s conf=%.4f ood=%s inference_ms=%s model=%s loads=%s",
                        pred_obj.pk, pred_obj.status, pred_obj.confidence, pred_obj.ood_reasons,
                        pred_obj.inference_ms, pred_obj.model_version, get_model_info().get("load_count"))
            return redirect("core:hasil", pk=pred_obj.pk)
        except Exception:
            logger.exception("Gagal memproses prediksi")
            if pred_obj.pk and pred_obj.gambar:
                pred_obj.gambar.delete(save=False)
                pred_obj.delete()
            context["error"] = "Gagal memproses gambar. Pastikan file gambar valid dan coba lagi."

    return render(request, "core/identifikasi.html", context)


def hasil(request, pk):
    pred = get_object_or_404(Prediksi, pk=pk)
    if not user_owns_prediction(request, pred):
        return HttpResponseForbidden("Anda tidak memiliki akses ke hasil ini.")

    pmap = _penyakit_map()
    top_items = []
    for item in pred.top_k or []:
        lid = item.get("label_id")
        penyakit = pmap.get(lid)
        top_items.append({
            **item,
            "confidence_pct": round(float(item.get("confidence", 0)) * 100, 2),
            "penyakit": penyakit,
        })

    penyakit_hasil = pmap.get(pred.label_id_hasil)
    feedback_existing = getattr(pred, "umpan_balik", None)
    feedback_form = UmpanBalikForm(instance=feedback_existing)

    context = {
        "pred": pred,
        "penyakit": penyakit_hasil,
        "top_items": top_items,
        "status_label": status_label(pred.status),
        "confidence_pct": round(pred.confidence * 100, 2),
        "feedback_form": feedback_form,
        "feedback_existing": feedback_existing,
        "threshold_high_pct": round(pred.threshold_high * 100),
        "threshold_low_pct": round(pred.threshold_low * 100),
        "ood_reasons": pred.ood_reasons or [],
    }
    return render(request, "core/hasil.html", context)


@require_POST
def kirim_umpan_balik(request, pk):
    pred = get_object_or_404(Prediksi, pk=pk)
    if not user_owns_prediction(request, pred):
        return HttpResponseForbidden("Anda tidak memiliki akses ke hasil ini.")
    instance = getattr(pred, "umpan_balik", None)
    form = UmpanBalikForm(request.POST, instance=instance)
    if form.is_valid():
        fb = form.save(commit=False)
        fb.prediksi = pred
        fb.save()
        messages.success(request, "Terima kasih, umpan balik Anda tersimpan.")
    else:
        messages.error(request, "Umpan balik tidak valid. Periksa isian Anda.")
    return redirect("core:hasil", pk=pred.pk)


def riwayat(request):
    if request.user.is_authenticated:
        qs = Prediksi.objects.filter(user=request.user)
    else:
        ensure_session_key(request)
        qs = Prediksi.objects.filter(session_key=request.session.session_key, user__isnull=True)
    qs = qs.order_by("-created_at")[:100]
    pmap = _penyakit_map()
    items = []
    for p in qs:
        items.append({
            "pred": p,
            "penyakit": pmap.get(p.label_id_hasil),
            "confidence_pct": round(p.confidence * 100, 2),
            "status_label": status_label(p.status),
        })
    return render(request, "core/riwayat.html", {"items": items})


@require_POST
def hapus_prediksi(request, pk):
    pred = get_object_or_404(Prediksi, pk=pk)
    if not user_owns_prediction(request, pred):
        return HttpResponseForbidden("Anda tidak memiliki akses ke hasil ini.")
    if pred.gambar:
        pred.gambar.delete(save=False)
    pred.delete()
    messages.success(request, "Riwayat prediksi berhasil dihapus.")
    return redirect("core:riwayat")
