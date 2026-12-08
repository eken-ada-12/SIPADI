# SIPADI

**SIPADI (Sistem Identifikasi Penyakit Daun Padi)** adalah aplikasi web Django untuk membantu petani melakukan **identifikasi awal** penyakit padi dari **foto daun** menggunakan klasifikasi citra berbasis AI.

> Hasil sistem bersifat identifikasi awal, bukan diagnosis pasti. Sistem tidak memberikan dosis atau rekomendasi pestisida spesifik. Konfirmasi ke penyuluh/ahli pertanian tetap dianjurkan.

## Ringkasan Status (2026-12-02)
- **Model aktif:** MobileNetV3-Small, **7 kelas terlatih** (label 0,1,2,3,4,5,7).
- **Label 6:** "Gambar tidak sesuai / gejala tidak dikenali" adalah **status hasil** dari gerbang OOD + ambang keyakinan, **bukan kelas terlatih**.
- **Dataset:** `dataset/` sudah dimaterialisasi (500 gambar terpilih; train 50/label untuk 0-5,7; val 11/label; test 10-11/label; label 6 = 0).
- **Aplikasi Django:** terintegrasi (`core`), upload/inferensi/hasil/riwayat/feedback/admin aktif.
- **Evaluasi 7 kelas (test, seed43):** accuracy 0.7671, macro-F1 0.7556. Ini baseline, bukan klaim akurasi produksi.

## Fitur
- Beranda dan petunjuk pengambilan foto daun.
- Unggah dan validasi gambar (JPEG/PNG/WEBP, maks 5 MB, maks 20 MP).
- Identifikasi AI 7 kelas terlatih + status label 6 via OOD/ambang.
- Hasil: label, confidence, top-3, status tidak pasti, alasan OOD/kualitas (jika ada), disclaimer.
- Informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan menghubungi penyuluh) dikelola admin.
- Riwayat identifikasi dan umpan balik pengguna.
- Admin Django untuk penyakit/prediksi/umpan balik.

## Label Kelas (nomor tetap)
| No | Label | Nama ilmiah/Inggris | Status model |
|---:|---|---|---|
| 0 | Padi sehat | Healthy leaf | Terlatih |
| 1 | Hawar daun bakteri | Bacterial Leaf Blight | Terlatih |
| 2 | Bercak cokelat | Brown Spot | Terlatih |
| 3 | Hawar pelepah | Sheath Blight | Terlatih |
| 4 | Tungro | Tungro | Terlatih |
| 5 | Bercak cokelat sempit | Narrow Brown Leaf Spot | Terlatih |
| 6 | Gambar tidak sesuai / gejala tidak dikenali | Out-of-scope / Unknown | **Status hasil OOD/ambang, bukan kelas terlatih** |
| 7 | Blas | Leaf Blast | Terlatih |

## Ambang dan Status Hasil
- **HIGH:** 0,75 (configurable `SIPADI_CONF_HIGH`)
- **LOW:** 0,50 (configurable `SIPADI_CONF_LOW`)
- **OOD gate:** aktif (configurable `SIPADI_OOD_ENABLED`), kalibrasi di `models/ood_calibration.json`.
- Hasil menjadi **tidak yakin / label 6** bila: confidence rendah, OOD terdeteksi, atau kualitas gambar tidak layak.

## Teknologi
- **Backend:** Python, Django 5.x
- **Database:** SQLite (pengembangan)
- **Frontend:** Django Templates, Bootstrap 5, CSS/JS vanilla
- **AI/Citra:** PyTorch, torchvision, Pillow, scikit-learn, numpy, imagehash
- **Tools:** VS Code, Cloudflare Quick Tunnel (dev)

## Struktur Penting
- `config/` - konfigurasi Django.
- `core/` - app utama (model, view, form, services, templates, static, migrations).
- `ml/` - pipeline ML aktif (config, dataset, model, train, evaluate, predict, ood, calibrate_ood).
- `scripts/prepare_dataset.py` - persiapan dataset (dry-run default; **dry-run tetap menulis manifest/report**).
- `scripts/dataset_mapping.json` - mapping sumber dataset ke label/status/lisensi.
- `dataset/` - dataset terstruktur `train|val|test/0..7` (label 6 kosong).
- `data-gambar/` - sumber data mentah (tidak dipindah oleh skrip).
- `models/` - artefak aktif: `best_model.pth`, `class_names.json`, `ood_calibration.json`, checkpoint seed.
- `reports/` - laporan dataset, evaluasi, audit, materialisasi.
- `docs/` - dokumen perubahan, audit, keputusan, pelatihan, integrasi.
- `tests/` - test mapping/OOD.

## Artefak Lama (DEPRECATED)
Artefak berikut **scope lama K1-K4/bukan_blas** dan **tidak dipakai alur utama Django**:
- `artifacts/labels.json`, `artifacts/sipadi_efficientnet_b0*.pt`
- `notebooks/sipadi_blas_training.ipynb`
- `src/predict.py`

Jangan hapus sembarangan tanpa keputusan arsip; perlakukan sebagai referensi historis.

## Menjalankan (Windows)
Default aplikasi sekarang **aman untuk produksi**: `DEBUG=False` dan `DJANGO_SECRET_KEY` wajib dari environment.

**Pengembangan lokal** (aktifkan DEBUG agar media/static dilayani Django dan error detail tampil):
```powershell
.\padi\Scripts\Activate.ps1
$env:DJANGO_DEBUG="True"
python manage.py migrate
python manage.py runserver 8000
```

**Produksi** (contoh minimum; gunakan secret acak panjang):
```powershell
$env:DJANGO_DEBUG="False"
$env:DJANGO_SECRET_KEY="<secret-acak-panjang>"
$env:DJANGO_ALLOWED_HOSTS="domain-anda.example.com"
python manage.py migrate
python manage.py runserver 8000
```
Jika `DJANGO_DEBUG=False` (default) dan `DJANGO_SECRET_KEY` tidak diset, Django berhenti dengan `ImproperlyConfigured` dan pesan jelas.

Variabel lain (opsional): lihat `.env.example`.
```powershell
$env:SIPADI_CONF_HIGH="0.75"
$env:SIPADI_CONF_LOW="0.50"
$env:SIPADI_OOD_ENABLED="True"
```

**Media saat `DEBUG=False`:** `config/urls.py` hanya menambahkan route media ketika `DEBUG=True`. Saat produksi, Django **tidak** menyajikan `media/`; gunakan web server (Nginx/Apache) atau object storage untuk `MEDIA_ROOT`/`MEDIA_URL`. Jangan menambahkan route media statis di produksi.

## Pengujian
```powershell
.\padi\Scripts\Activate.ps1
python manage.py test
```
Status terakhir: **13 test, OK** (2026-12-02). Catatan: beberapa test dapat menulis file media sementara.

## Batasan
- Identifikasi awal dari foto daun padi, bukan diagnosis pasti.
- Tidak memberikan dosis atau rekomendasi pestisida spesifik.
- Label 6 saat ini adalah status hasil OOD/ambang, bukan kelas model terlatih.
- Dataset publik memiliki status lisensi TBD; verifikasi sebelum publikasi/deployment.
- Kualitas hasil dipengaruhi domain shift (sumber publik vs kondisi lapangan).

## Dokumen Kunci
- `REQUIREMENTS.txt` - kebutuhan teknis FR/NFR/DR/AR dan status aktual.
- `TODO.md` - rencana kerja dan status.
- `docs/AUDIT_STATUS_20261202.md` - audit read-only kondisi proyek.
- `docs/KEPUTUSAN_DAN_TERBUKA.md` - keputusan final dan pertanyaan terbuka.
- `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md` - log perubahan kebutuhan.