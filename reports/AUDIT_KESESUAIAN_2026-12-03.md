# Audit Kesesuaian dan Status Kemajuan SIPADI

- Tanggal audit: 2026-12-03
- Lokasi: `D:\workshop\SIPADI`
- Mode: **READ-ONLY** — tidak mengubah dataset, model, kode, dokumen utama, atau database; tidak melatih/migrasi/aktivasi model.
- File yang dibuat: `reports/AUDIT_KESESUAIAN_2026-12-03.md` (hanya file ini).
- Bukti: output perintah, isi file, hitung file/split/hash, dan artefak laporan yang sudah ada.

## Metode dan batasan

- **Terverifikasi** = dibuktikan langsung dari isi file/perintah pada workspace ini.
- **Klaim dokumen** = tertulis di dokumen, belum/tidak dibuktikan ulang secara independen.
- Perintah read-only yang dijalankan: `manage.py check`, `manage.py test -v 2` (memakai DB test Django `file:memorydb_default?mode=memory&cache=shared`), hitung file/split/hash, pencarian teks, dan pembacaan artefak model/laporan.
- Tidak dijalankan: training, migrasi DB proyek, aktivasi model, copy dataset, instalasi dependency.
- Dokumen `.docx` tidak dibaca isinya; audit mengacu pada dokumen teks yang diminta.

---

## Ringkasan Status Tahapan

| Tahap | Status | Ringkas |
|---|---|---|
| Fase 1 — Dokumen kebutuhan | **SELESAI (dokumen), SEBAGIAN (keputusan)** | 8 label dan perubahan ruang lingkup tercatat; sejumlah keputusan masih terbuka. |
| Fase 2 — Dataset | **SELESAI untuk `dataset_v2` (500, leakage 0), SEBAGIAN untuk data mentah** | `dataset_v2` PASS integrity; lisensi TBD; `data-gambar/Rice` belum dipetakan; review konflik terbuka. |
| Fase 3 — Model | **SELESAI baseline + v2, v2 BELUM aktif** | Model lama aktif di Django; v2 seed43 tersedia tetapi belum diaktifkan; metrik lama berasal dari dataset yang masih punya 37 pasangan bocor transform/burst. |
| Fase 4 — Aplikasi Django | **BERJALAN** | `check` dan 13 test OK; hardening produksi (HTTPS/proxy/static/media) belum selesai. |
| Fase 5 — Pengujian & dokumentasi | **SEBAGIAN** | Unit/integrasi dasar ada; browser/E2E, UAT petani, dan review konten pakar belum. |
| Git | **BELUM** | `Test-Path .git` = `False`; baseline repository belum ada. |

---

## 1. Data

### 1.1 Jumlah gambar per label/split (terverifikasi)

| Dataset | Split | 0 | 1 | 2 | 3 | 4 | 5 | 7 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `dataset/` (lama) | train | 50 | 50 | 50 | 50 | 50 | 50 | 50 | 350 |
| `dataset/` (lama) | val | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 77 |
| `dataset/` (lama) | test | 10 | 11 | 10 | 11 | 11 | 10 | 10 | 73 |
| `dataset_v2/` (baru) | train | 50 | 50 | 50 | 50 | 50 | 50 | 50 | 350 |
| `dataset_v2/` (baru) | val | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 77 |
| `dataset_v2/` (baru) | test | 10 | 11 | 10 | 11 | 11 | 10 | 10 | 73 |

- Bukti: hitung file per split/label dan `manifest.csv`.
- Kedua manifest: `rows=6633`, `selected=500`, split `train=350`, `val=77`, `test=73`.
- Total per label terpilih = 71 atau 72. Klaim dokumen "500 gambar, 50/11/10-11 per split" **cocok**.

### 1.2 Integrity/leakage `dataset_v2` (terverifikasi)

- `reports/v2/integrity_check.md`: ADA, **PASS** — expected 500, actual 500, missing 0, duplicate destination 0, MD5 mismatch 0, MD5 across split 0, transform/burst leakage 0.
- Verifikasi mandiri hash MD5 seluruh gambar `dataset_v2`: `files=500`, `unique_hash=500`, `duplicate_hash_groups=0`, `cross_split_hash_groups=0`, `cross_label_hash_groups=0`.
- **Tidak ada kebocoran hash identik lintas split/label pada `dataset_v2`.**

### 1.3 Label 6

- `dataset/` dan `dataset_v2/` tidak memiliki folder label 6 (`label6 dirs: 0`).
- `ml/config.py`: `LABEL_IDS=[0,1,2,3,4,5,7]`, `num_classes=7`.
- Label 6 dipakai sebagai status hasil OOD/ambang, bukan kelas terlatih; didukung `ml/ood.py`, `ml/calibrate_ood.py`, `models/ood_calibration.json`, `core/services.py`, dan tampilan hasil.
- **Terverifikasi: label 6 bukan kelas terlatih dan tidak punya data training.**

### 1.4 Lisensi sumber (klaim dokumen)

- `scripts/dataset_mapping.json` dan `REQUIREMENTS.txt` mencatat lisensi semua sumber sebagai **TBD**:
  - Mendeley `g7tcwvshff.1`
  - RiceLeafBD Sylhet `kx9rx8p2mz.1`
  - RiceLeafBD Savar `sjkptpgv79.1`
  - UCI 486
  - Folder `Rice`
  - Dataset lama
- **Belum ada lisensi sumber yang terverifikasi; belum boleh diklaim bebas digunakan untuk publikasi/produksi.**

### 1.5 `data-gambar/Rice` dan review konflik

- `data-gambar/Rice/orginal`: 585 file; `data-gambar/Rice/augmented`: 743 file; total 1328 file.
- Mapping `Rice`: `TBD/EXCLUDE` di `scripts/dataset_mapping.json`; laporan v2 menyatakan TBD dilewati. **Belum dipetakan/dipakai.**
- `reports/v2/review_konflik.html`: ADA (31.138 byte, 2026-12-02 21:32:13).
- TODO dan KEPUTUSAN menandai 4 pasangan NBS vs Normal dan grup Sheath sebagai review manual yang masih terbuka; keputusan label belum diambil.
- **Status: belum ditinjau/ditutup.**

---

## 2. Model

### 2.1 Artefak model (terverifikasi)

| Path | Size (byte) | Modified | Status pakai |
|---|---:|---|---|
| `models/best_model.pth` | 6.233.471 | 2026-12-01 23:44:32 | **AKTIF default aplikasi** |
| `models/class_names.json` | 628 | 2026-12-02 00:00:11 | **AKTIF default aplikasi** |
| `models/ood_calibration.json` | 1.706 | 2026-12-02 18:34:13 | **AKTIF default aplikasi** |
| `models/seed42_best.pth` | 6.233.471 | 2026-12-01 23:38:24 | arsip eksperimen lama |
| `models/seed43_best.pth` | 6.233.471 | 2026-12-01 23:44:32 | arsip; identik dengan model aktif |
| `models/seed44_best.pth` | 6.233.471 | 2026-12-02 00:03:30 | arsip eksperimen lama |
| `models/smoke_best.pth` | 6.233.221 | 2026-12-01 23:29:31 | smoke test |
| `models/v2/best_model.pth` | 6.233.663 | 2026-12-03 22:43:57 | **BELUM aktif** (v2) |
| `models/v2/class_names.json` | 628 | 2026-12-02 00:00:11 | v2 |
| `models/v2/ood_calibration.json` | 1.718 | 2026-12-03 23:03:38 | v2 |
| `models/v2/seed42_best.pth` | 6.233.663 | 2026-12-03 22:17:43 | v2 |
| `models/v2/seed43_best.pth` | 6.233.663 | 2026-12-03 22:43:57 | v2 |
| `models/v2/seed44_best.pth` | 6.233.663 | 2026-12-03 22:56:38 | v2 |

- MD5 `models/best_model.pth` = `models/seed43_best.pth` (`2FB8F58DA5FA3A7659786B0131690329`).
- MD5 `models/v2/best_model.pth` = `models/v2/seed43_best.pth` (`658F074D9C712ED96AB79C46F1D5FF8F`).
- Bukti pemuat aktif: `core/ml_loader.py` dan `config/settings.py` default ke `models/best_model.pth` dan `models/ood_calibration.json`; `ml/config.py` juga menunjuk model lama.
- **Tidak ada kode aplikasi yang menunjuk `models/v2/`.**

### 2.2 Artefak training/evaluasi v2

`reports/v2/training/` berisi:

- `konfigurasi.md`, `perbandingan.md`, `ringkasan_metrik.md`, `analisis_kesalahan.md`, `selection.json`
- `confusion_matrix_test_aggregate.csv/.png`
- `train_seed42.csv`, `train_seed43.csv`, `train_seed44.csv`
- Per seed: `eval_val/eval_test` (JSON+MD), confusion matrix (CSV+PNG), `per_class_metrics_val/test.csv`, `misclassified_val/test.csv`

**Semua artefak utama v2 tersedia.**

### 2.3 Metrik (terverifikasi dari laporan)

| Model | Split | Accuracy | Macro-F1 | Sumber |
|---|---|---:|---:|---|
| Lama seed43 (aktif default) | test | 0.7671 | 0.7556 | `reports/evaluasi_model.md`, `reports/eval_seed43_test.json` |
| Lama mean 3 seed | test | 0.7443 ± 0.0233 | 0.7350 ± 0.0268 | `reports/evaluasi_model.md` |
| V2 seed43 (best by val, belum aktif) | val | 0.7273 | 0.7147 | `reports/v2/training/selection.json` |
| V2 seed43 | test | 0.8082 | 0.8102 | `reports/v2/training/ringkasan_metrik.md` |
| V2 mean 3 seed | val | 0.6970 ± 0.0270 | 0.6951 ± 0.0198 | `reports/v2/training/ringkasan_metrik.md` |
| V2 mean 3 seed | test | 0.7945 ± 0.0362 | 0.7951 ± 0.0283 | `reports/v2/training/ringkasan_metrik.md` |

- Angka di README/TODO/KEPUTUSAN/REQUIREMENTS **cocok** dengan laporan.
- Caveat: test set lama dan v2 tidak identik; peningkatan angka v2 tidak boleh disebut perbaikan bersih (+0,04 s.d. +0,06).
- **Caveat penting:** `reports/evaluasi_model.md` menyebut "leakage 0", sedangkan `reports/v2/compare_before_after.md` menemukan **37 pasangan bocor transform/burst lintas split pada dataset lama** dan 0 pada `dataset_v2`. Keduanya memakai definisi leakage berbeda; kalimat "leakage 0" pada evaluasi model lama berpotensi menyesatkan dan perlu dikoreksi/diberi catatan.

### 2.4 Konsistensi konfigurasi/label

- `models/class_names.json` dan `models/v2/class_names.json`: 7 entri, `label_id` `[0,1,2,3,4,5,7]`; index 6 dipetakan ke `label_id` 7 (Blas).
- `ml/config.py`: `num_classes=7`, `LABEL_IDS=[0,1,2,3,4,5,7]`.
- `core/services.py`, form, view, dan template memakai label 0-5,7 untuk penyakit; label 6 hanya status OOD.
- **Konsisten.**

### 2.5 Kalibrasi OOD

- Aktif (`models/ood_calibration.json`): n=77; `energy_min=2.1357006549835207`, `entropy_max=1.6167909979820247`, `maxprob_min=0.30350596010684966`, `sharpness_min=12.247354110914783`.
- V2 (`models/v2/ood_calibration.json`): n=77; `energy_min=1.858516240119934`, `entropy_max=1.719745099544525`, `maxprob_min=0.2950985491275787`, `sharpness_min=14.954302419997514`.
- Kalibrasi v2 dihitung pada val v2; belum dipakai aplikasi.

---

## 3. Aplikasi Django

### 3.1 Hasil perintah (terverifikasi)

- `python manage.py check`
  - Output: `System check identified no issues (0 silenced).`
  - Exit code: `0`.
- `python manage.py test -v 2`
  - Output: `Found 13 test(s)`, `Ran 13 tests in 9.415s`, `OK`.
  - Exit code: `0`.
  - DB test: `file:memorydb_default?mode=memory&cache=shared` (bukan `db.sqlite3`).
  - Migrasi `core.0001`, `0002`, `0003` dijalankan pada DB test.
- `RealInferenceTests` memuat `models/best_model.pth`, melakukan inferensi nyata pada 3 gambar, menghasilkan 2 normal dan 1 tidak yakin.
- Lingkungan uji memakai `PYTHONDONTWRITEBYTECODE=1` dan secret dummy via env; tidak menulis bytecode ke proyek.

### 3.2 Fitur MVP vs kode dan pengujian

| Fitur | Status | Bukti |
|---|---|---|
| Beranda & petunjuk | ADA & TERUJI | `core/views.py`, `core/templates/core/home.html`; `PageTests.test_home_page_renders` OK |
| Unggah + validasi gambar (JPEG/PNG/WEBP, 5 MB, 20 MP, EXIF dibersihkan) | ADA & TERUJI | `core/services.py:validate_and_clean_upload`; 3 test `UploadValidationTests` OK |
| Identifikasi AI 7 kelas | ADA & TERUJI | `core/ml_loader.py`, `ml/predict.py`; `RealInferenceTests` dan mapping test OK |
| Hasil + top-3 + status tidak pasti + alasan OOD | ADA & TERUJI | `core/views.py:hasil`, `templates/core/hasil.html`; 5 test `PredictionViewTests` OK |
| Informasi penyakit & riwayat admin CRUD | ADA, **BELUM TERUJI langsung** | `core/admin.py`, `core/models.py`, migrasi seed 7 penyakit; tidak ada test admin CRUD eksplisit |
| Riwayat identifikasi | ADA, **BELUM TERUJI khusus** | `core/views.py:riwayat`, `hapus_prediksi`; tidak ada test khusus riwayat |
| Umpan balik | ADA & TERUJI | `UmpanBalikForm`, `kirim_umpan_balik`; `test_feedback_saved` OK |
| Login admin & kelola konten | ADA, **BELUM TERUJI langsung** | `admin.site.urls`, `core/admin.py`; role/permission admin tidak diuji dalam suite |

### 3.3 Parameter dokumen vs kode (terverifikasi)

- Ambang: `SIPADI_CONF_HIGH=0.75`, `SIPADI_CONF_LOW=0.50`; dipakai `core/services.py:get_thresholds`. **Cocok.**
- Upload: JPEG/PNG/WEBP, maksimal 5 MB, maksimal 20 MP; validasi MIME + ekstensi + EXIF cleaning. **Cocok.**
- OOD/kualitas: aktif default; `ml/ood.py` dan `models/ood_calibration.json` aktif; `status_from_result` memaksa `tidak_yakin` bila OOD. **Cocok.**
- Daftar penyakit: seed migrasi berisi 7 label 0-5,7 dengan `status_verifikasi=draft` dan sumber "perlu dicek"; **konten awal ada, belum diverifikasi pakar.**
- Dosis/pestisida spesifik: pencarian `pestisida|dosis|insektisida|fungisida|herbisida|bakterisida|ml/liter|gram/liter|cc/liter|semprotkan|racun` pada `core/*.py`, `ml/*.py`, `config/settings.py`, dan template tidak menemukan rekomendasi spesifik. **Terverifikasi tidak ada di kode/template** (isi DB dapat berubah via admin).
- `reports/konten_perlu_verifikasi.md` menegaskan semua entri penyakit masih draft dan tidak ada dosis/merek/URL yang dikarang.

### 3.4 Keamanan & deployment (terverifikasi)

- `DEBUG` default `False`; `DJANGO_SECRET_KEY` wajib via env saat non-test/DEBUG; fallback hanya untuk test/DEBUG.
- `ALLOWED_HOSTS` default: `127.0.0.1`, `localhost`, `.trycloudflare.com`.
- `CSRF_TRUSTED_ORIGINS` default: `https://*.trycloudflare.com`.
- Saat `DEBUG=False`: `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `SECURE_CONTENT_TYPE_NOSNIFF=True`.
- Risiko yang belum selesai:
  - Tidak ada `SECURE_PROXY_SSL_HEADER`.
  - Tidak ada HSTS / `SECURE_SSL_REDIRECT`.
  - Tidak ada penyajian static/media produksi (WhiteNoise/web server/object storage).
  - `config/urls.py` hanya melayani media saat `DEBUG=True`.
  - Cookie Secure membuat login admin via HTTP lokal gagal.
- Status tunnel Cloudflare: hanya klaim README/TODO; audit tidak menguji tunnel.
- **Kesiapan produksi: BELUM.**

---

## 4. Dokumen dan Kesesuaian Kebutuhan

### 4.1 Checklist `TODO.md`

Perhitungan baris checkbox saat audit:

- `[x]`: 30
- `[~]`: 14
- `[ ]`: 23

Catatan: `docs/AUDIT_STATUS_20261202.md` mencatat 11/0/35; itu status historis 2026-12-02, bukan kondisi saat ini.

### 4.2 Klaim dokumen vs bukti

| Klaim | Status | Bukti/catatan |
|---|---|---|
| 8 label (0-7), 7 kelas terlatih, label 6 = OOD | **COCOK** | `REQUIREMENTS`, `README`, `ml/config.py`, `class_names.json`, test |
| Dataset 500 gambar, split 350/77/73 | **COCOK** | manifest + hitung file |
| `dataset_v2` leakage 0 | **COCOK** | integrity PASS + hash check mandiri |
| Model v2 belum aktif | **COCOK** | loader/settings menunjuk model lama; TODO/KEPUTUSAN mencatat belum aktif |
| Metrik seed43 lama 0.7671/0.7556, v2 mean 0.7945/0.7951 | **COCOK** | laporan evaluasi dan ringkasan v2 |
| Dataset lama leakage 0 | **TIDAK TEPAT secara absolut** | `evaluasi_model.md` menyebut 0, tetapi `reports/v2/compare_before_after.md` menemukan 37 pasangan bocor transform/burst pada dataset lama |
| Lisensi semua sumber | **BELUM** | semua TBD |
| `data-gambar/Rice` sudah dipetakan | **BELUM** | TBD/EXCLUDE |
| Review 4 pasangan NBS vs Normal & grup Sheath selesai | **BELUM** | TODO `[~]`, galeri tersedia, keputusan belum diambil |
| Konten penyakit siap pakar | **BELUM** | semua draft, `reports/konten_perlu_verifikasi.md` |
| UAT petani/penyuluh | **BELUM** | TODO `[ ]`; tidak ada bukti UAT |
| 13 test Django OK | **COCOK** | run audit 13 test OK |
| CRUD admin termasuk cakupan test | **BELUM TERPENUHI** | `REQUIREMENTS` menyebut CRUD admin; suite tidak punya test admin CRUD |
| Produksi HTTPS/static/media siap | **BELUM** | TODO `[ ]`; settings belum lengkap |
| Repositori Git sudah ada | **BELUM** | `Test-Path .git` = `False` |

### 4.3 Dokumen yang perlu diperbarui

- `reports/evaluasi_model.md`: tambahkan catatan bahwa "leakage 0" memakai definisi lama; sebutkan 37 pasangan bocor transform/burst yang ditemukan pada audit v2.
- `docs/AUDIT_STATUS_20261202.md`: tandai sebagai dokumen historis; angka 12 test dan checklist 11/0/35 sudah tidak berlaku.
- `TODO.md`: item review/lisensi/produksi masih terbuka; status "sebagian" sudah sesuai.
- `README.md`: klaim status dan metrik utama sudah sesuai; tetap perlu menegaskan model v2 belum aktif dan lisensi TBD.

---

## 5. Ketidaksesuaian Terpenting

1. **Klaim leakage model lama menyesatkan.** `reports/evaluasi_model.md` menyebut leakage 0, tetapi audit v2 menemukan 37 pasangan bocor transform/burst lintas split pada dataset lama. Metrik model aktif (0.7671/0.7556) harus diberi label historis/tidak bersih.
2. **Lisensi seluruh sumber dataset masih TBD.** Belum ada bukti izin penggunaan; ini blocker publikasi/deployment.
3. **Review data belum tuntas.** `data-gambar/Rice` (1.328 file) belum dipetakan; 4 pasangan NBS vs Normal dan grup Sheath masih terbuka; keputusan label belum diambil.
4. **Kesiapan produksi belum terpenuhi.** Static/media tidak disajikan saat `DEBUG=False`; belum ada HTTPS/proxy/HSTS; tunnel Cloudflare belum diuji sebagai produksi; Git belum diinisialisasi.
5. **Cakupan pengujian dan validasi konten belum lengkap.** Test admin CRUD/riwayat tidak ada; browser/E2E, UAT petani, dan review pakar belum; konten penyakit masih draft.

---

## 6. Langkah Berikutnya

1. Koreksi dokumentasi: beri catatan leakage pada `reports/evaluasi_model.md`, tandai `docs/AUDIT_STATUS_20261202.md` sebagai historis, dan pastikan semua klaim metrik menyebut konteks dataset.
2. Verifikasi lisensi per sumber dataset dan catat bukti izin sebelum publikasi/deployment.
3. Tutup review `data-gambar/Rice`, 4 pasangan NBS vs Normal, dan grup Sheath; jika ada perubahan label, ulangi materialisasi/evaluasi yang terdampak.
4. Tambah test admin CRUD/riwayat dan lakukan UAT/browser test serta review konten oleh pakar/penyuluh.
5. Putuskan aktivasi v2 secara eksplisit (jangan aktifkan tanpa persetujuan), lalu selesaikan hardening deployment dan inisialisasi Git/baseline.

---

## 7. Kesimpulan

- **Fondasi teknis berjalan:** dataset v2 500 gambar PASS, model 7 kelas tersedia, Django `check` bersih, dan 13 test OK.
- **Belum siap produksi:** lisensi TBD, review data terbuka, konten belum diverifikasi pakar, UAT belum, dan deployment static/media/HTTPS belum selesai.
- **Model v2 belum aktif** dan tidak boleh diaktifkan tanpa keputusan eksplisit.
- **Klaim metrik lama perlu dikoreksi** agar tidak menyesatkan terkait kebocoran transform/burst.
