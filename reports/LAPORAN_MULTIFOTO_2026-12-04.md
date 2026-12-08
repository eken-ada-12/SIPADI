# Laporan Implementasi Multifoto SIPADI

- **Tanggal:** 2026-12-04
- **Lingkup:** Alur identifikasi 3 foto pada aplikasi Django SIPADI
- **Backup sebelum perubahan:** `docs/backup_2026-12-04_multifoto/`
- **Model aktif:** `models/best_model.pth` (MobileNetV3-Small, 7 kelas terlatih: 0,1,2,3,4,5,7)

## 1. Ringkasan

Alur identifikasi diubah dari satu foto menjadi **tiga foto wajib** per prediksi. Setiap foto divalidasi, dibersihkan, diinferensi, dan disimpan sebagai `PrediksiFoto`. Hasil gabungan disimpan di `Prediksi` beserta metadata status. Data lama satu foto tetap kompatibel.

Implementasi tidak melakukan training ulang, tidak mengganti model aktif, dan tidak menimpa `models/`, `models/v2/`, `dataset/`, `dataset_v2/`, maupun `data-gambar/`.

## 2. Perubahan Utama

### Data dan migrasi
- `Prediksi` mendapat field:
  - `jumlah_foto` (default `1`, data lama tetap valid)
  - `analysis_meta` (JSON, default `dict`)
- Model baru `PrediksiFoto`:
  - relasi `prediksi` dengan `related_name="fotos"`
  - `urutan`, `foto`, `label_id_hasil`, `confidence`, `top_k`, `probabilities`
  - `status`, `is_used`, `ood_reasons`, `quality_metrics`
  - `model_version`, `inference_ms`, `created_at`
  - unique constraint `(prediksi, urutan)`
- Migrasi baru: `core/migrations/0004_prediksi_analysis_meta_prediksi_jumlah_foto_and_more.py`.
- Migrasi bersifat aditif dan sudah diterapkan ke `db.sqlite3` pengembangan.

### Form dan validasi
- Form baru `IdentifikasiForm` dengan field `foto_1`, `foto_2`, `foto_3`.
- Fallback legacy field `image` dipertahankan agar 13 test lama dan pemanggil lama tetap berfungsi.
- Validasi server-side:
  - ketiga foto wajib
  - JPEG/PNG/WebP, maks 5 MB per foto, maks 20 MP
  - MIME/format nyata diperiksa
  - foto identik antar slot ditolak memakai hash SHA-256
  - EXIF/GPS dibersihkan sebelum disimpan
- Batas request ditambahkan:
  - `DATA_UPLOAD_MAX_MEMORY_SIZE = 20 MB`
  - `FILE_UPLOAD_MAX_MEMORY_SIZE = 6 MB`

### Inferensi gabungan
- File baru `ml/multifoto.py`.
- Setiap foto diinferensi dengan model aktif dan output `Predictor` kini menyertakan vektor `probabilities` penuh.
- Probabilitas softmax per foto dirata-ratakan dengan bobot sama.
- Kurang dari 2 foto valid:
  - `status="tidak_yakin"`
  - `analysis_meta.needs_retake=True`
  - label penyakit tidak ditampilkan
- Label teratas antar foto valid berbeda dan masing-masing > LOW 0,50:
  - `analysis_meta.inconsistent=True`
  - status `tidak_yakin`
  - label gabungan tidak ditampilkan
- Status DB tetap memakai pilihan lama `normal/kemungkinan/tidak_yakin`; teks “Perlu foto ulang” dan “Hasil tidak konsisten” diturunkan dari `analysis_meta`.

### UI dan admin
- Halaman unggah memiliki 3 slot foto, preview, status pemilihan, dan tombol proses yang aktif setelah 3 foto dipilih.
- Halaman hasil menampilkan:
  - 3 foto yang dianalisis beserta top-1, confidence, dan status dipakai/tidak
  - hasil gabungan, confidence, top-3
  - penanda perlu foto ulang/tidak konsisten
  - alasan OOD/kualitas dan disclaimer
- Riwayat menampilkan thumbnail 3 foto (atau 1 foto untuk data lama) dan status hasil.
- Admin menampilkan `PrediksiFoto` sebagai inline dan halaman admin tersendiri.

## 3. Pengujian

### Otomatis
- `python manage.py check` -> tidak ada masalah.
- `python manage.py makemigrations --check --dry-run` -> tidak ada perubahan model tertunda.
- `python manage.py test core` -> **23 test OK**:
  - 13 test lama tetap lulus
  - 10 test multifoto baru:
    - rata-rata tiga foto konsisten
    - 2 foto valid tetap diizinkan
    - <2 foto valid -> perlu foto ulang
    - label berbeda di atas LOW -> tidak konsisten
    - unggah 3 foto menyimpan 3 `PrediksiFoto` + hasil gabungan
    - form menolak unggahan kurang dari 3 foto
    - foto duplikat ditolak
    - halaman hasil menampilkan penanda perlu foto ulang
    - halaman hasil menampilkan penanda tidak konsisten
    - riwayat menampilkan 3 foto

### Manual (smoke test)
- Menggunakan 3 foto dari `dataset_v2/test` label 0, 1, dan 7 melalui Django test client.
- Hasil: prediksi tersimpan, `jumlah_foto=3`, 3 `PrediksiFoto`, halaman hasil dan riwayat HTTP 200.
- Contoh hasil smoke test: ketiga foto valid, tetapi label teratas berbeda sehingga sistem menandai **tidak konsisten** dan tidak menampilkan label gabungan.
- Data prediksi hasil smoke test sudah dihapus dari DB dan file fotonya dibersihkan.
- Smoke test ini hanya menguji alur, **bukan** evaluasi akurasi multifoto.

## 4. Kepatuhan Batasan

- Tidak ada training ulang.
- Tidak ada perubahan pada `models/`, `models/v2/`, `dataset/`, `dataset_v2/`, atau `data-gambar/`.
- Model aktif tetap `models/best_model.pth`; `models/v2/` belum diaktifkan.
- Migrasi baru bersifat aditif; migrasi lama tidak diubah.
- Riwayat lama satu foto tetap dapat ditampilkan melalui `Prediksi.gambar`.
- Tidak ada klaim kuantitatif bahwa akurasi meningkat karena multifoto.

## 5. Keterbatasan dan Keputusan Terbuka

- Gabungan memakai rata-rata probabilitas berbobot sama; pembobotan kualitas belum dipakai karena belum divalidasi.
- Form mewajibkan 3 foto, tetapi hasil tetap dapat dihitung bila hanya 2 dari 3 foto valid.
- Belum ada dataset evaluasi multi-foto; peningkatan akurasi belum terukur.
- Sistem menolak foto identik, tetapi tidak dapat menjamin ketiga foto berasal dari tanaman yang sama.
- Teks/sudut pengambilan foto ketiga masih dapat disesuaikan setelah UAT.

## 6. Langkah Lanjut yang Disarankan

1. UAT dengan petani/penyuluh untuk memastikan instruksi 3 sudut foto mudah dipahami.
2. Siapkan data evaluasi multi-foto untuk mengukur dampak penggabungan.
3. Putuskan apakah bobot kualitas diperlukan setelah data evaluasi tersedia.
4. Review konten penyakit dan teks status “Perlu foto ulang”/“Hasil tidak konsisten” oleh pakar.
