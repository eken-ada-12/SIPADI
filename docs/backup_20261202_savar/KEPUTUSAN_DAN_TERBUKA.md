# Keputusan Final dan Pertanyaan Terbuka - SIPADI

- **Tanggal:** 2026-12-02
- **Dasar:** `docs/AUDIT_STATUS_20261202.md`, hasil sinkronisasi dokumen.
- **Sifat:** Dokumen keputusan (bukan kode). Semua perubahan kode berada di luar lingkup dokumen ini.

---

## 1. Keputusan Final

### D1. Model 7 kelas terlatih + label 6 sebagai status hasil
- Model aktif adalah **MobileNetV3-Small** dengan **7 kelas terlatih**: label **0,1,2,3,4,5,7**.
- Label **6 "Gambar tidak sesuai / gejala tidak dikenali"** adalah **STATUS HASIL** dari **gerbang OOD + ambang keyakinan**, **bukan kelas terlatih**.
- Konsekuensi dokumentasi:
  - FR-04, FR-07, AR-04, AR-05, DR-01, DR-06, dan bagian status/lingkup harus menyebut hal ini secara konsisten.
  - Jangan menulis "model 8 kelas" tanpa kualifikasi; tulis "7 kelas terlatih + label 6 via OOD/ambang".
- Bukti implementasi:
  - `ml/config.py`: `num_classes=7`, `LABEL_IDS=[0,1,2,3,4,5,7]`.
  - `models/class_names.json`: 7 entri.
  - `ml/ood.py`, `ml/calibrate_ood.py`, `models/ood_calibration.json`.
  - `core/services.py`, `core/views.py`, `core/templates/core/hasil.html`.

### D2. Ambang operasional
- Implementasi mengikuti **HIGH 0,75 / LOW 0,50**, configurable.
- Env: `SIPADI_CONF_HIGH` (default 0.75), `SIPADI_CONF_LOW` (default 0.50).
- Status hasil menjadi tidak yakin/label 6 bila confidence rendah, OOD terdeteksi, atau kualitas gambar tidak layak.
- Ini menggantikan angka "awal 0,70" pada dokumen lama; nilai tetap dapat diubah setelah evaluasi.

### D3. Format upload
- Mengikuti implementasi: **JPEG/PNG/WEBP**.
- Maksimum **5 MB** (`SIPADI_MAX_UPLOAD_BYTES`).
- Maksimum **20 MP** (`SIPADI_MAX_IMAGE_PIXELS`), validasi MIME/format nyata server-side.

### D4. Arsitektur
- Arsitektur aktif: **MobileNetV3-Small** (transfer learning ImageNet, klasifikasi PyTorch).
- **Artefak lama ditandai DEPRECATED (tidak dihapus):**
  - `artifacts/labels.json` dan `artifacts/sipadi_efficientnet_b0*.pt` (EfficientNet, K1-K4/bukan_blas).
  - `notebooks/sipadi_blas_training.ipynb` (EfficientNet K1-K4).
  - `src/predict.py` (alur inferensi lama; alur utama memakai `core/ml_loader.py` + `ml/predict.py`).

### D5. Default settings aman (2026-12-02)
- `DEBUG` default **False**.
- `DJANGO_SECRET_KEY` **wajib** dari environment saat `DEBUG=False`; jika kosong, Django berhenti dengan `ImproperlyConfigured` dan pesan jelas.
- Fallback secret hanya untuk `DEBUG=True`/test, tidak untuk produksi.
- `.env.example` disediakan sebagai template.
- Saat `DEBUG=False`, cookie secure + `SECURE_CONTENT_TYPE_NOSNIFF` + `X_FRAME_OPTIONS=DENY` aktif.
- Django **tidak** melayani `media/` saat `DEBUG=False` (route media hanya didaftarkan jika `DEBUG=True`); produksi wajib memakai web server/object storage.
- Pengembangan lokal: set `DJANGO_DEBUG=True` (lihat README).

---

## 2. Dampak ke Dokumen Lain
- `README.md`: status, label, ambang, format upload, struktur folder, artefak deprecated.
- `TODO.md`: checkbox Fase 2-4 disesuaikan bukti; L47 diperbaiki; item baru dari audit.
- `REQUIREMENTS.txt`: status per FR/NFR/DR/AR diperbarui; AR-04 diganti; format upload dan label 6 disesuaikan.
- `docs/AUDIT_STATUS_20261202.md`: tetap sebagai bukti audit (tidak diubah isinya, hanya rujukan).

---

## 3. Pertanyaan Terbuka yang Tersisa

### P1. Data label 6 jika ingin dilatih
- Saat ini label 6 **tidak punya data latih** (`dataset/*/6` = 0).
- Perlu keputusan produk: tetap sebagai status OOD, atau dilatih sebagai kelas model.
- Jika dilatih: sumber data (non-padi, buram, gejala luar daftar; kandidat subset UCI leaf smut) dan volume per kategori harus ditetapkan.
- **Status: TBD.**

### P2. Savar 3150 vs 2545
- `data-gambar/RiceLeafBD_Savar` berisi **3150** file gambar; halaman dataset menyebut **2545**.
- Selisih **605** tidak terjelaskan dari isi repo (augmentasi=0, duplikat MD5=3, non-gambar=3).
- PDF deskripsi/lisensi tidak dapat dibaca saat audit (tidak ada pustaka PDF; instalasi dilarang).
- **Status: TIDAK DITEMUKAN / perlu verifikasi ke sumber resmi.**

### P3. Duplikat lintas label
- Ditemukan **81 grup MD5 identik** di lebih dari satu folder/label sumber (**162 file**).
- Contoh: `Healthy _leaf` vs `Tungro`; `Brown Spot` vs `RiceLeafBD_Sylhet/Bacterial Leaf Blight`; `Tungro Virus` vs `RiceLeafBD_Sylhet`.
- Skrip sudah menolak cross-label duplicate (162 file ditolak), tetapi akar masalah pelabelan sumber perlu ditinjau manual.
- **Status: perlu tinjauan manusia; keputusan label final TBD.**

### P4. Lisensi dataset
- Semua sumber berstatus **TBD**:
  - `10.17632/g7tcwvshff.1`
  - `10.17632/sjkptpgv79.1`
  - `10.17632/kx9rx8p2mz.1`
  - UCI Rice Leaf Diseases id 486
- Verifikasi lisensi wajib sebelum publikasi/deployment.
- **Status: TBD.**

### P5. Dataset lama 6 folder (K1-K4/bukan_blas)
- `data-gambar/labels.csv` dan mapping masih merujuk folder lama (`daun sehat`, `daun gejala blas`, `batang*`, `bukan penyakit blas`) yang **TIDAK DITEMUKAN** di workspace saat ini.
- Keputusan lama: arsip read-only, tidak dimigrasikan ke label baru.
- **Status: lokasi/keberadaan TBD; perlu keputusan cari atau nyatakan tidak dipakai.**

### P6. `data-gambar/Rice` (1328 file)
- Belum dipetakan (585 original + 743 augmented), status **TBD/EXCLUDE**.
- Perlu inspeksi visual/metadata sebelum dipakai; jangan dipetakan tanpa bukti kelas.
- **Status: TBD.**

### P7. Git dan artefak besar
- Proyek **bukan repo Git** (`.git` tidak ditemukan); belum ada riwayat/rollback.
- Perlu `git init`, `.gitignore` (venv, db, media, cache, dataset/model besar), dan kebijakan LFS/storage untuk artefak.
- **Status: belum.**

### P8. Hardening produksi
- **Selesai dasar (D5):** `DEBUG` default **False**, `DJANGO_SECRET_KEY` wajib via env saat DEBUG=False, `.env.example`, cookie secure/nosniff/X-Frame-Options saat DEBUG=False.
- **Masih terbuka:** `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` domain produksi nyata, HTTPS/proxy (`SECURE_PROXY_SSL_HEADER`/HSTS), dan penyajian `media/` via web server/object storage.
- **Status: sebagian (dasar selesai; deployment belum diuji).**

### P9. Pengujian pasca-OOD
- **Selesai:** `python manage.py test` 2026-12-02 → **13 test, OK** (0 gagal, 0 error), termasuk `tests/test_ood.py` dan `core/tests.py`.
- **Status: selesai.**

### P10. UAT dan review pakar
- Review konten pertanian oleh penyuluh/ahli dan UAT dengan petani belum dilakukan.
- **Status: belum.**

---

## 4. Catatan Historis
- Perubahan OOD (label 6 sebagai status hasil) dikerjakan **sebelum** instruksi audit read-only dan **sudah ada di disk**; audit tidak mengubah/menghapusnya.
- Tanggal keputusan dokumen ini: **2026-12-02**.
