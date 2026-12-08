from django.contrib import admin
from .models import Penyakit, Prediksi, UmpanBalik


@admin.register(Penyakit)
class PenyakitAdmin(admin.ModelAdmin):
    list_display = ("label_id", "nama", "status_verifikasi", "updated_at")
    list_filter = ("status_verifikasi",)
    search_fields = ("nama", "nama_en", "deskripsi")


@admin.register(Prediksi)
class PrediksiAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "user", "status", "label_id_hasil", "confidence", "model_version")
    list_filter = ("status", "label_id_hasil", "model_version", "created_at")
    search_fields = ("user__username", "session_key", "model_version")
    readonly_fields = ("created_at", "inference_ms", "model_version", "top_k", "confidence", "status", "threshold_high", "threshold_low", "label_id_hasil")


@admin.register(UmpanBalik)
class UmpanBalikAdmin(admin.ModelAdmin):
    list_display = ("id", "prediksi", "hasil_sesuai", "label_koreksi", "created_at")
    list_filter = ("hasil_sesuai", "label_koreksi")
    search_fields = ("prediksi__id", "catatan")
