from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("identifikasi/", views.identifikasi, name="identifikasi"),
    path("penyakit-lain/", views.penyakit_lain, name="penyakit_lain"),
    path("hasil/<int:pk>/", views.hasil, name="hasil"),
    path("hasil/<int:pk>/umpan-balik/", views.kirim_umpan_balik, name="kirim_umpan_balik"),
    path("riwayat/", views.riwayat, name="riwayat"),
    path("riwayat/<int:pk>/hapus/", views.hapus_prediksi, name="hapus_prediksi"),
]
