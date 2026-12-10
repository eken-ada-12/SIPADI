import logging

from django.conf import settings
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from ml.multifoto import combine_photo_results

from .data_penyakit import PENYAKIT_EDUKASI
from .forms import IdentifikasiForm, UmpanBalikForm
from .ml_loader import predict_image, get_model_info
from .models import Penyakit, Prediksi, PrediksiFoto
from .services import (
    ensure_session_key,
    file_sha256,
    get_thresholds,
    result_status_label,
    status_from_result,
    status_label,
    user_owns_prediction,
    validate_and_clean_upload,
)
from .constants import MODEL_LABEL_IDS

logger = logging.getLogger(__name__)

FOTO_FIELDS = {1: "foto_1", 2: "foto_2", 3: "foto_3"}


def _penyakit_map():
    return {p.label_id: p for p in Penyakit.objects.filter(dimodelkan=True, label_id__in=list(MODEL_LABEL_IDS))}


def _edukasi_penyakit_list():
    return list(Penyakit.objects.filter(dimodelkan=False).order_by("label_id"))


def _delete_uploaded_file(field):
    if not (field and field.name):
        return
    try:
        field.delete(save=False)
    except Exception:
        logger.exception("Gagal menghapus file upload %s", field.name)


def _identifikasi_context(form=None, error=None):
    return {
        "form": form or IdentifikasiForm(),
        "error": error,
        "max_mb": int(getattr(settings, "SIPADI_MAX_UPLOAD_BYTES", 5 * 1024 * 1024) // (1024 * 1024)),
    }


def _photo_items(pred):
    items = []
    for pf in pred.fotos.all():
        top = pf.top_k[0] if pf.top_k else None
        items.append({
            "obj": pf,
            "nama": top.get("name") if top else "Top-1 tidak tersedia",
            "label_id": pf.label_id_hasil,
            "confidence_pct": round((pf.confidence or 0) * 100, 2),
            "status_label": status_label(pf.status or "tidak_yakin"),
            "is_used": pf.is_used,
            "reasons": pf.ood_reasons or [],
        })
    return items


def _save_photo_result(pf, result):
    top_k = result.get("top_k", [])
    pf.label_id_hasil = top_k[0].get("label_id") if top_k else None
    pf.confidence = float(result.get("confidence", 0.0))
    pf.top_k = top_k
    pf.probabilities = result.get("probabilities", [])
    pf.status = status_from_result(result)
    pf.is_used = not (result.get("is_ood") or result.get("ood_reasons"))
    pf.ood_reasons = result.get("ood_reasons", [])
    pf.quality_metrics = result.get("quality_metrics", {})
    pf.model_version = result.get("model_version", "")
    pf.inference_ms = result.get("inference_ms")
    pf.save()


def _photo_result_payload(pf):
    return {
        "probabilities": pf.probabilities,
        "is_ood": bool(pf.ood_reasons),
        "ood_reasons": pf.ood_reasons,
        "is_used": pf.is_used,
        "label_id": pf.label_id_hasil,
        "confidence": pf.confidence or 0.0,
        "top_k": pf.top_k,
        "model_version": pf.model_version,
        "inference_ms": pf.inference_ms,
    }


def home(request):
    model_penyakit = list(Penyakit.objects.filter(dimodelkan=True).order_by("label_id"))
    context = {
        "features": [
            {"title": "Unggah 3 Foto", "desc": "Ambil foto area gejala, seluruh daun, dan sisi lain dari tanaman yang sama."},
            {"title": "Identifikasi Awal AI", "desc": "Model AI membantu mengenali indikasi penyakit daun padi."},
            {"title": "Saran Tindak Lanjut", "desc": "Dapatkan informasi umum dan saran tindak lanjut yang aman."},
        ],
        "steps": [
            "Ambil 3 foto daun padi: area gejala dekat, seluruh daun/pelepah, dan sisi lain.",
            "Unggah ketiga foto melalui sistem SIPADI.",
            "Lihat hasil identifikasi awal, top-3, dan saran umum.",
        ],
        "categories": [(str(p.label_id), p.nama) for p in model_penyakit],
        "model_count": len([p for p in model_penyakit if p.label_id != 0]),
    }
    return render(request, "core/home.html", context)


def _identifikasi_single(request, image):
    context = _identifikasi_context()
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
        jumlah_foto=1,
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
        _delete_uploaded_file(pred_obj.gambar)
        if pred_obj.pk:
            pred_obj.delete()
        context["error"] = "Gagal memproses gambar. Pastikan file gambar valid dan coba lagi."

    return render(request, "core/identifikasi.html", context)


def _identifikasi_multifoto(request):
    form = IdentifikasiForm(request.POST, request.FILES)
    context = _identifikasi_context(form=form)
    if not form.is_valid():
        return render(request, "core/identifikasi.html", context)

    seen_hashes = {}
    for urutan, field in FOTO_FIELDS.items():
        upload = form.cleaned_data[field]
        digest = file_sha256(upload)
        if digest in seen_hashes:
            form.add_error(
                field,
                f"Foto {urutan} sama persis dengan Foto {seen_hashes[digest]}. Gunakan foto yang berbeda.",
            )
        else:
            seen_hashes[digest] = urutan

    if form.errors:
        return render(request, "core/identifikasi.html", context)

    cleaned_files = {}
    for urutan, field in FOTO_FIELDS.items():
        try:
            cleaned_files[urutan] = validate_and_clean_upload(form.cleaned_data[field])
        except ValidationError as e:
            form.add_error(field, e.messages[0] if e.messages else "Gambar tidak valid.")

    if form.errors:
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
        jumlah_foto=3,
    )
    saved_photos = []
    result_payloads = []
    try:
        cleaned_1, filename_1, _fmt_1 = cleaned_files[1]
        pred_obj.gambar.save(filename_1, cleaned_1, save=True)

        for urutan in (1, 2, 3):
            cleaned, filename, _fmt = cleaned_files[urutan]
            if urutan == 1:
                path = pred_obj.gambar.path
                pf = PrediksiFoto(prediksi=pred_obj, urutan=urutan, foto=pred_obj.gambar.name)
            else:
                pf = PrediksiFoto(prediksi=pred_obj, urutan=urutan)
                pf.foto.save(filename, cleaned, save=True)
                saved_photos.append(pf)
                path = pf.foto.path

            result = predict_image(path, top_k=int(getattr(settings, "SIPADI_TOP_K", 3)))
            _save_photo_result(pf, result)
            result_payloads.append(_photo_result_payload(pf))

        high, low = get_thresholds()
        combined = combine_photo_results(result_payloads, high=high, low=low)
        pred_obj.label_id_hasil = combined["label_id"]
        pred_obj.confidence = float(combined["confidence"])
        pred_obj.top_k = combined["top_k"]
        pred_obj.status = combined["status"]
        pred_obj.threshold_high = high
        pred_obj.threshold_low = low
        pred_obj.model_version = result_payloads[0].get("model_version", "")
        pred_obj.inference_ms = sum(float(p.get("inference_ms") or 0.0) for p in result_payloads)
        pred_obj.ood_reasons = combined["reasons"]
        pred_obj.quality_metrics = {
            "photos": [
                {
                    "urutan": item["obj"].urutan,
                    "metrics": item["obj"].quality_metrics,
                    "is_used": item["obj"].is_used,
                }
                for item in _photo_items(pred_obj)
            ]
        }
        pred_obj.analysis_meta = combined["meta"]
        pred_obj.save()
        logger.info(
            "SIPADI multifoto predict id=%s status=%s conf=%.4f valid=%s retake=%s inconsistent=%s inference_ms=%s model=%s loads=%s",
            pred_obj.pk,
            pred_obj.status,
            pred_obj.confidence,
            combined["meta"].get("valid_count"),
            combined["meta"].get("needs_retake"),
            combined["meta"].get("inconsistent"),
            pred_obj.inference_ms,
            pred_obj.model_version,
            get_model_info().get("load_count"),
        )
        return redirect("core:hasil", pk=pred_obj.pk)
    except Exception:
        logger.exception("Gagal memproses prediksi multifoto")
        for pf in saved_photos:
            _delete_uploaded_file(pf.foto)
        _delete_uploaded_file(pred_obj.gambar)
        if pred_obj.pk:
            pred_obj.delete()
        context = _identifikasi_context(error="Gagal memproses 3 foto. Pastikan file gambar valid dan coba lagi.")
        return render(request, "core/identifikasi.html", context)


def identifikasi(request):
    if request.method == "POST":
        if any(field in request.FILES for field in FOTO_FIELDS.values()):
            return _identifikasi_multifoto(request)
        image = request.FILES.get("image")
        if image:
            return _identifikasi_single(request, image)
        return render(
            request,
            "core/identifikasi.html",
            _identifikasi_context(error="Silakan pilih 3 foto terlebih dahulu."),
        )
    return render(request, "core/identifikasi.html", _identifikasi_context())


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
    photos = _photo_items(pred)
    meta = pred.analysis_meta or {}

    context = {
        "pred": pred,
        "penyakit": penyakit_hasil,
        "top_items": top_items,
        "photos": photos,
        "status_label": result_status_label(pred),
        "confidence_pct": round(pred.confidence * 100, 2),
        "feedback_form": feedback_form,
        "feedback_existing": feedback_existing,
        "threshold_high_pct": round(pred.threshold_high * 100),
        "threshold_low_pct": round(pred.threshold_low * 100),
        "ood_reasons": pred.ood_reasons or [],
        "needs_retake": bool(meta.get("needs_retake")),
        "inconsistent": bool(meta.get("inconsistent")),
        "show_edukasi_link": bool(meta.get("needs_retake") or meta.get("inconsistent") or pred.status == "tidak_yakin"),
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
    qs = qs.prefetch_related("fotos").order_by("-created_at")[:100]
    pmap = _penyakit_map()
    items = []
    for p in qs:
        items.append({
            "pred": p,
            "penyakit": pmap.get(p.label_id_hasil),
            "confidence_pct": round(p.confidence * 100, 2),
            "status_label": result_status_label(p),
            "photos": _photo_items(p),
        })
    return render(request, "core/riwayat.html", {"items": items})


def penyakit_lain(request):
    return render(request, "core/penyakit_lain.html", {"items": PENYAKIT_EDUKASI})


@require_POST
def hapus_prediksi(request, pk):
    pred = get_object_or_404(Prediksi, pk=pk)
    if not user_owns_prediction(request, pred):
        return HttpResponseForbidden("Anda tidak memiliki akses ke hasil ini.")
    for pf in pred.fotos.all():
        if pf.foto:
            pf.foto.delete(save=False)
    if pred.gambar:
        pred.gambar.delete(save=False)
    pred.delete()
    messages.success(request, "Riwayat prediksi berhasil dihapus.")
    return redirect("core:riwayat")
