# SIPADI

**SIPADI (Sistem Identifikasi Penyakit Daun Padi)** adalah aplikasi web Django untuk membantu petani melakukan **identifikasi awal** penyakit padi dari **foto daun** menggunakan klasifikasi citra berbasis AI.

> Hasil sistem bersifat identifikasi awal, bukan diagnosis pasti. Sistem tidak memberikan dosis atau rekomendasi pestisida spesifik. Konfirmasi ke penyuluh/ahli pertanian tetap dianjurkan.

## Ringkasan Status (2026-12-04)
- **Model aktif di aplikasi:** MobileNetV3-Small, **7 kelas terlatih** (label 0,1,2,3,4,5,7), artefak `models/best_model.pth`.
- **Alur unggah:** **3 foto wajib** per identifikasi (area gejala, seluruh daun/pelepah, sisi lain). Hasil per foto dan hasil gabungan disimpan. Migrasi `core.0004` sudah diterapkan; riwayat lama 1 foto tetap dapat ditampilkan.
- **Model v2 (retraining dataset_v2, BELUM aktif):** ada di `models/v2/` (best seed43 by val). Test mean 3 seed 0.7945 acc / 0.7951 macro-F1; val mean 0.6970 / 0.6951. **Belum diaktifkan** di Django; keputusan aktivasi terpisah. Lihat `reports/v2/training/perbandingan.md`.
- **Evaluasi model lama (test, seed43):** accuracy 0.7671, macro-F1 0.7556. Baseline historis, bukan klaim akurasi produksi; angkanya tidak sepenuhnya sebanding dengan v2 (lihat perbandingan).
- **Label 6:** "Gambar tidak sesuai / gejala tidak dikenali" adalah **status hasil** dari gerbang OOD + ambang keyakinan, **bukan kelas terlatih**.
- **Dataset:** `dataset/` (lama, aktif di workflow lama) dan `dataset_v2/` (500 gambar, integrity PASS, leakage 0) tersedia. Aplikasi masih memakai artefak model lama.
- **Audit Savar (2026-12-02):** 3150 file lokal semuanya JPEG/RGB 300x300 tanpa EXIF; 3147 MD5 unik; estimasi unik T=6 = 2293. Selisih 605 vs angka resmi 2545 **tidak searah** dan **bukan augmentasi sederhana**; penyebab pasti TIDAK DAPAT DIPASTIKAN. Lihat `reports/audit_savar.md`.
- **Aplikasi Django:** terintegrasi (`core`), upload/inferensi/hasil/riwayat/feedback/admin aktif.

## Fitur
- Beranda dan petunjuk pengambilan 3 foto daun.
- Unggah dan validasi **3 foto** (JPEG/PNG/WEBP, maks 5 MB per foto, maks 20 MP per foto).
- Identifikasi AI 7 kelas terlatih + status label 6 via OOD/ambang.
- Hasil per foto + hasil gabungan: label, confidence, top-3, status tidak pasti, alasan OOD/kualitas, disclaimer.
- Penanda **Perlu foto ulang** bila kurang dari 2 foto valid, dan **Hasil tidak konsisten** bila label teratas foto valid saling berbeda.
- Informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan menghubungi penyuluh) dikelola admin.
- Riwayat identifikasi (3 foto atau data lama 1 foto) dan umpan balik pengguna.
- Admin Django untuk penyakit/prediksi/foto prediksi/umpan balik.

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

## Alur Multifoto
- Form identifikasi mewajibkan `foto_1`, `foto_2`, dan `foto_3`; tombol proses aktif setelah ketiganya dipilih.
- Server memvalidasi format, MIME/isi gambar, ukuran per foto, batas piksel, dan menolak foto yang identik (hash SHA-256 sama).
- Setiap foto menjalani inferensi model aktif, OOD/kualitas, top-3, dan disimpan di `PrediksiFoto` (urutan, hasil, probabilitas, alasan OOD, metrik kualitas, versi model, waktu inferensi).
- Hasil gabungan memakai **rata-rata probabilitas softmax** per foto dengan bobot sama. Belum ada pembobotan kualitas karena belum divalidasi.
- Hasil diberi `analysis_meta.needs_retake=True` bila kurang dari 2 foto valid; label penyakit tidak ditampilkan.
- Hasil diberi `analysis_meta.inconsistent=True` bila label teratas foto valid berbeda dan masing-masing di atas ambang LOW 0,50; status menjadi tidak yakin.
- `Prediksi.gambar` tetap diisi foto pertama agar riwayat lama dan kode yang masih membaca satu gambar tetap kompatibel.
- Klaim akurasi multifoto **belum tersedia**; alur ini belum diukur dengan dataset evaluasi multi-foto.

## Teknologi
- **Backend:** Python, Django 5.x
- **Database:** SQLite (pengembangan)
- **Frontend:** Django Templates, Bootstrap 5, CSS/JS vanilla
- **AI/Citra:** PyTorch, torchvision, Pillow, scikit-learn, numpy, imagehash
- **Tools:** VS Code, Cloudflare Quick Tunnel (dev)

## Struktur Penting
- `config/` - konfigurasi Django.
- `core/` - app utama (model, view, form, services, templates, static, migrations).
- `ml/` - pipeline ML aktif (config, dataset, model, train, evaluate, predict, ood, calibrate_ood, `multifoto.py`).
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

## Setup lingkungan
1. Salin template env lalu isi nilainya:
   ```powershell
   Copy-Item .env.example .env
   ```
2. Variabel wajib:
   - `DJANGO_SECRET_KEY` - wajib saat `DJANGO_DEBUG=False` (produksi). Buat nilai acak panjang:
     `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`
   - `DJANGO_DEBUG` - `True` untuk pengembangan lokal, `False` untuk produksi (default `False`).
   - `DJANGO_ALLOWED_HOSTS` - daftar host dipisah koma, mis. `127.0.0.1,localhost`.
   - `DJANGO_CSRF_TRUSTED_ORIGINS` - daftar origin dipisah koma, mis. `https://*.trycloudflare.com`.
3. Perbedaan lokal vs produksi:
   - **Lokal:** `DJANGO_DEBUG=True` (media/static dilayani Django, detail error tampil). `SECRET_KEY` boleh kunci dev.
   - **Produksi:** `DJANGO_DEBUG=False`, `DJANGO_SECRET_KEY` acak-panjang, `DJANGO_ALLOWED_HOSTS`/`DJANGO_CSRF_TRUSTED_ORIGINS` sesuai domain. Cookie `Secure` aktif, jadi akses lewat HTTPS.
4. `.env` dimuat otomatis lewat `python-dotenv` di `config/settings.py`, sehingga berlaku untuk `manage.py`, `runserver`, WSGI, dan ASGI. `.env` tidak di-commit; hanya `.env.example` yang di-commit.

## Menjalankan (Windows)
Default aplikasi sekarang **aman untuk produksi**: `DEBUG=False` dan `DJANGO_SECRET_KEY` wajib dari environment.

Settings memuat `.env` dari root proyek otomatis (variabel environment yang sudah diset tidak ditimpa). Salin `.env.example` menjadi `.env` untuk pengembangan lokal.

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

**Media/static saat `DEBUG=False`:** `config/urls.py` hanya menambahkan route media ketika `DEBUG=True`. Saat `DEBUG=False`, `runserver` juga **tidak** menyajikan static secara otomatis. Untuk produksi, gunakan web server (Nginx/Apache) atau object storage untuk `MEDIA_ROOT`/`MEDIA_URL`; jangan menambahkan route media statis di produksi.

**Demo lewat tunnel (mis. Cloudflare Quick Tunnel):**
- Opsi aman untuk demo lokal: set `DJANGO_DEBUG=True` (static/media dilayani Django).
- Jika tetap `DEBUG=False`, `runserver --insecure` dapat menyajikan static untuk demo, tetapi **bukan untuk produksi** dan media tetap tidak dilayani tanpa route/web server.
- Saat `DEBUG=False`, cookie `Secure` aktif; login admin lewat `http://127.0.0.1` akan gagal. Akses via HTTPS/tunnel, atau gunakan `DJANGO_DEBUG=True` untuk demo lokal.
- WhiteNoise belum dipasang; jangan mengklaim static produksi sudah siap.

## Pengujian
```powershell
.\padi\Scripts\Activate.ps1
python manage.py test
```
Status terakhir: **23 test, OK** (2026-12-04), termasuk 10 test multifoto baru dan 13 test lama. Catatan: beberapa test dapat menulis file media sementara.

## Batasan
- Identifikasi awal dari foto daun padi, bukan diagnosis pasti.
- Tidak memberikan dosis atau rekomendasi pestisida spesifik.
- Label 6 saat ini adalah status hasil OOD/ambang, bukan kelas model terlatih.
- Dataset publik memiliki status lisensi TBD; verifikasi sebelum publikasi/deployment.
- Jumlah Savar lokal (3150) berbeda dari angka resmi (2545); penyebab pasti belum dapat dipastikan (lihat `reports/audit_savar.md`).
- Kualitas hasil dipengaruhi domain shift (sumber publik vs kondisi lapangan).
- Hasil gabungan 3 foto memakai rata-rata probabilitas berbobot sama; belum ada bukti kuantitatif bahwa alur ini lebih akurat daripada 1 foto.
- Sistem memvalidasi foto yang identik, tetapi tidak menjamin ketiga foto berasal dari tanaman yang sama; kepatuhan pengambilan foto tetap tanggung jawab pengguna.

## Dokumen Kunci
- `REQUIREMENTS.txt` - kebutuhan teknis FR/NFR/DR/AR dan status aktual.
- `TODO.md` - rencana kerja dan status.
- `docs/AUDIT_STATUS_20261202.md` - audit read-only kondisi proyek.
- `reports/audit_savar.md` - audit dataset Savar (metadata, duplikat, near-duplicate, dampak split).
- `docs/KEPUTUSAN_DAN_TERBUKA.md` - keputusan final dan pertanyaan terbuka.
- `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md` - log perubahan kebutuhan.
- `reports/LAPORAN_MULTIFOTO_2026-12-04.md` - laporan implementasi dan pengujian alur 3 foto.