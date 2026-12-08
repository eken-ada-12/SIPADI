from django.conf import settings
from django.db import models

from .constants import PENYEBAB_CHOICES, PENYEBAB_TIDAK_ADA


class Penyakit(models.Model):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("verified", "Terverifikasi"),
    ]

    label_id = models.PositiveSmallIntegerField(unique=True)
    nama = models.CharField(max_length=200)
    nama_en = models.CharField(max_length=200, blank=True)
    penyebab = models.CharField(max_length=20, choices=PENYEBAB_CHOICES, default=PENYEBAB_TIDAK_ADA)
    dimodelkan = models.BooleanField(default=False)
    deskripsi = models.TextField(blank=True)
    gejala = models.TextField(blank=True)
    saran_penanganan_umum = models.TextField(blank=True)
    sumber_rujukan = models.TextField(blank=True)
    status_verifikasi = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["label_id"]

    def __str__(self):
        return f"{self.label_id} - {self.nama}"

    @property
    def is_draft(self):
        return self.status_verifikasi == "draft"

    @property
    def penyebab_label(self):
        return dict(PENYEBAB_CHOICES).get(self.penyebab, self.penyebab)


class Prediksi(models.Model):
    STATUS_CHOICES = [
        ("normal", "Normal"),
        ("kemungkinan", "Kemungkinan"),
        ("tidak_yakin", "Tidak yakin"),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="prediksi_list")
    session_key = models.CharField(max_length=40, blank=True, db_index=True)
    gambar = models.ImageField(upload_to="predictions/%Y/%m/")
    created_at = models.DateTimeField(auto_now_add=True)
    label_id_hasil = models.PositiveSmallIntegerField(null=True, blank=True)
    confidence = models.FloatField()
    top_k = models.JSONField(default=list)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES)
    threshold_high = models.FloatField()
    threshold_low = models.FloatField()
    model_version = models.CharField(max_length=200, blank=True)
    inference_ms = models.FloatField(null=True, blank=True)
    ood_reasons = models.JSONField(default=list, blank=True)
    quality_metrics = models.JSONField(default=dict, blank=True)
    jumlah_foto = models.PositiveSmallIntegerField(default=1)
    analysis_meta = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"]),
            models.Index(fields=["label_id_hasil"]),
            models.Index(fields=["model_version"]),
        ]

    def __str__(self):
        return f"Prediksi #{self.pk} label={self.label_id_hasil} status={self.status}"


class PrediksiFoto(models.Model):
    prediksi = models.ForeignKey(Prediksi, on_delete=models.CASCADE, related_name="fotos")
    urutan = models.PositiveSmallIntegerField()
    foto = models.ImageField(upload_to="predictions/%Y/%m/")
    label_id_hasil = models.PositiveSmallIntegerField(null=True, blank=True)
    confidence = models.FloatField(null=True, blank=True)
    top_k = models.JSONField(default=list, blank=True)
    probabilities = models.JSONField(default=list, blank=True)
    status = models.CharField(max_length=20, choices=Prediksi.STATUS_CHOICES, blank=True)
    is_used = models.BooleanField(default=True)
    ood_reasons = models.JSONField(default=list, blank=True)
    quality_metrics = models.JSONField(default=dict, blank=True)
    model_version = models.CharField(max_length=200, blank=True)
    inference_ms = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["urutan"]
        constraints = [
            models.UniqueConstraint(fields=["prediksi", "urutan"], name="unique_prediksi_foto_urutan"),
        ]

    def __str__(self):
        return f"Foto {self.urutan} untuk Prediksi #{self.prediksi_id}"


class UmpanBalik(models.Model):
    HASIL_CHOICES = [
        ("ya", "Ya"),
        ("tidak", "Tidak"),
        ("tidak_tahu", "Tidak tahu"),
    ]

    prediksi = models.OneToOneField(Prediksi, on_delete=models.CASCADE, related_name="umpan_balik")
    hasil_sesuai = models.CharField(max_length=20, choices=HASIL_CHOICES)
    label_koreksi = models.PositiveSmallIntegerField(null=True, blank=True)
    catatan = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"UmpanBalik untuk Prediksi #{self.prediksi_id}: {self.hasil_sesuai}"
