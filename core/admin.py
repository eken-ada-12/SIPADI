from django.contrib import admin
from .models import Penyakit, Prediksi, PrediksiFoto, UmpanBalik


@admin.register(Penyakit)
class PenyakitAdmin(admin.ModelAdmin):
    list_display = ("label_id", "nama", "status_verifikasi", "updated_at")
    list_filter = ("status_verifikasi",)
    search_fields = ("nama", "nama_en", "deskripsi")


class PrediksiFotoInline(admin.TabularInline):
    model = PrediksiFoto
    extra = 0
    readonly_fields = ("created_at", "top_k", "probabilities", "ood_reasons", "quality_metrics")


@admin.register(Prediksi)
class PrediksiAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "user", "jumlah_foto", "status", "label_id_hasil", "confidence", "model_version")
    list_filter = ("status", "jumlah_foto", "label_id_hasil", "model_version", "created_at")
    search_fields = ("user__username", "session_key", "model_version")
    readonly_fields = ("created_at", "inference_ms", "model_version", "top_k", "confidence", "status", "threshold_high", "threshold_low", "label_id_hasil", "analysis_meta")
    inlines = (PrediksiFotoInline,)


@admin.register(PrediksiFoto)
class PrediksiFotoAdmin(admin.ModelAdmin):
    list_display = ("id", "prediksi", "urutan", "label_id_hasil", "confidence", "status", "is_used")
    list_filter = ("status", "is_used", "label_id_hasil")
    search_fields = ("prediksi__id",)


@admin.register(UmpanBalik)
class UmpanBalikAdmin(admin.ModelAdmin):
    list_display = ("id", "prediksi", "hasil_sesuai", "label_koreksi", "created_at")
    list_filter = ("hasil_sesuai", "label_koreksi")
    search_fields = ("prediksi__id", "catatan")
