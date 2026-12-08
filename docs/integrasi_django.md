# Integrasi Model ML ke Django (Tahap 4)

## Ringkasan
- Aplikasi Django menggunakan helper `core/ml_loader.py` (lazy singleton, `threading.Lock`) yang membungkus `ml.predict.Predictor`.
- Model: `models/best_model.pth` + `models/class_names.json` (kontrak dari Tahap 3). Tidak mengubah file di `ml/` secara fungsional.
- Alur lama `src/predict.py`/artefak `artifacts/` **tidak dipakai** alur utama (tetap ada di repo, tidak dihapus).

## Arsitektur alur
1. User unggah gambar di `/identifikasi/` (`core.views.identifikasi_padi`), form `UnggahGambarForm`.
2. Validasi ukuran (`SIPADI_MAX_UPLOAD_BYTES`, default 5 MB), ekstensi (JPG/PNG/WebP), dan verifikasi gambar (`PIL`). EXIF/GPS dibersihkan sebelum simpan (gambar disimpan ke `media/predictions/%Y/%m/`).
3. Gambar disimpan sebagai `Prediksi.gambar` (uuid). Prediksi dipanggil via `core.ml_loader.predict_image()` -> `ml.predict.Predictor.predict()`.
4. Status ditentukan di Django (`core.services.tentukan_status`) berdasarkan `confidence` tertinggi dan threshold:
   - `SIPADI_CONF_HIGH` (default 0.75) -> `normal`
   - `SIPADI_CONF_LOW` (default 0.50) -> `kemungkinan` bila >= LOW dan < HIGH
   - `< SIPADI_CONF_LOW` -> `tidak_yakin` (tidak menampilkan penyakit spesifik sebagai jawaban; top-3 tetap ditampilkan)
5. Hasil disimpan di DB (`Prediksi`) lalu redirect ke `/hasil/<id>/`.
6. Umpan balik disimpan lewat `UmpanBalik` (anon/session-aware).

## Perbedaan alur lama vs baru
| Aspek | Lama | Baru (Tahap 4) |
|---|---|---|
| Inference | `src/predict.py` | `ml.predict` via `core/ml_loader.py` |
| Artefak | `artifacts/*` | `models/best_model.pth`, `models/class_names.json` |
| Output kelas | K1/K2 + `bukan_blas` | Label 0..5,7 + `status tidak_yakin` (confidence rendah); **tanpa deteksi non-padi otomatis** |
| Grad-CAM | Ada (opsional) | **Tidak tersedia** (dihapus dari alur baru; catat keterbatasan) |
| Penyimpanan hasil | Session (sementara) | Database (`Prediksi`, `Penyakit`, `UmpanBalik`) |
| URL hasil | `/hasil/` | `/hasil/<pk>/` |

## Threshold & status
- Konfigurasi: `config/settings.py` (`SIPADI_CONF_HIGH`, `SIPADI_CONF_LOW`). Nilai default 0.75 / 0.50 (diset di Django, bukan dari `ml.predict.is_unknown`).
- `ml.predict.is_unknown` (threshold model internal, default 0.5) masih dikembalikan dari model, tetapi **status utama UI** ditentukan oleh threshold Django di atas.

## Loader singleton (bukti load count)
- `core/ml_loader.py` memakai `_model_lock` + `_PREDICTOR_SINGLETON`; `get_load_count()` menghitung jumlah load model nyata.
- Log: `SIPADI ML model loaded count=...` saat load pertama; `SIPADI predict ... loads=...` setiap prediksi.
- **Verifikasi runserver autoreload**: saat autoreload, proses bisa restart; load ulang boleh terjadi pada proses baru. Yang penting adalah tidak load berulang dalam satu proses request beruntun (lihat log `loads` tidak naik tanpa load baru).

## Model tidak dimuat dua kali
- Hindari membuat `Predictor()` di luar helper. Selalu pakai `core.ml_loader.predict_image()` / `get_predictor()`.

## Keamanan & privasi
- Unggahan: validasi MIME/ekstensi + verifikasi gambar + EXIF dibersihkan (`core.services.clean_image_exif`).
- Akses hasil/riwayat: pemilik (user login / session anon yang sama) atau staf.
- `Prediksi.user` nullable; anon memakai `session_key`.

## Tampilan UI (Tahap 4)
- Desain lama dipertahankan: Bootstrap 5.3.3 CDN, Bootstrap Icons, font Plus Jakarta Sans, palet/komponen seperti di `core/templates/core/base.html` dan `core/static/core/style.css`.
- Halaman: `home`, `identifikasi` (upload), `hasil/<pk>/` (top-3, confidence, status, saran), `riwayat`, hapus via POST.
- Status ditampilkan dengan teks + ikon/badge (tidak hanya warna).

## Keterbatasan
- Bukan diagnosis pasti; tidak ada saran dosis/merek.
- Tidak ada deteksi gambar non-padi oleh model (hanya kewaspadaan confidence rendah dan panduan foto).
- Grad-CAM tidak tersedia di alur baru.
- Konten `Penyakit` bersifat draft dan perlu verifikasi pakar (lihat `reports/konten_perlu_verifikasi.md`).

## File terkait
- `core/ml_loader.py`, `core/services.py`, `core/views.py`, `core/models.py`, `core/migrations/0002_seed_penyakit.py`
- `ml/predict.py`, `models/best_model.pth`, `models/class_names.json`
