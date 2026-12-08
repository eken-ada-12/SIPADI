# AUDIT STATUS PROYEK SIPADI

- **Tanggal audit:** 2026-12-02
- **Lokasi:** `D:\workshop\SIPADI`
- **Sifat:** READ-ONLY. Tidak ada training, instalasi, migrasi, atau perubahan file proyek selama audit.
- **Metode:** membaca file, menghitung file/hash, dan membaca artefak laporan yang sudah ada.
- **Catatan penting:** `scripts/prepare_dataset.py --dry-run` **tetap menulis** `dataset/manifest.csv` dan `reports/*` (baris 714-814), sehingga **tidak dijalankan** agar tetap read-only. Angka dry-run diambil dari artefak yang sudah ada: `reports/dataset_report.md` (Mode: DRY-RUN) dan `reports/dataset_report_group_split.md` (Mode: COPY).
- **Catatan pra-audit:** sebelum instruksi audit, di sesi ini sempat dikerjakan fitur OOD label 6 (file `ml/ood.py`, `ml/calibrate_ood.py`, migrasi `0003`, dll.). Perubahan itu **sudah ada di disk** dan dilaporkan apa adanya di bagian 8; audit tidak mengubah/menghapusnya.

---

## Tabel Ringkasan Tahap

| Tahap | Status | Bukti (path/angka) |
|---|---|---|
| Fase 1 - Dokumen kebutuhan 8 label | **SELESAI (dokumen), SEBAGIAN (keputusan)** | `REQUIREMENTS.txt`, `README.md`, `TODO.md`, `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md` memakai label 0-7; backup ada di `docs/backup_20261201/` (4 file) |
| Fase 2 - Persiapan dataset | **SEBAGIAN** | `dataset/` terisi 500 gambar; label 6 = 0; `data-gambar/Rice` belum dipetakan; lisensi TBD |
| Fase 3 - Pelatihan & evaluasi | **SEBAGIAN** | Model 7 kelas (label 6 ditunda) MobileNetV3-Small; `models/best_model.pth`; evaluasi test ada; belum 8 kelas |
| Fase 4 - Django & DB | **SEBAGIAN** | App `core` aktif, inferensi 7 kelas, riwayat/feedback/admin; label 6 tidak dilatih; OOD gate baru (pra-audit) |
| Fase 5 - Pengujian & dokumentasi | **SEBAGIAN** | 12 test Django lulus (run terakhir sebelum perubahan OOD); browser/UAT/review pakar belum |
| Git | **BELUM / TIDAK DITEMUKAN** | Tidak ada folder `.git`; bukan repository Git |

---

## 1. Dokumen Kebutuhan

### 1.1 Pemakaian 8 label
`REQUIREMENTS.txt`, `TODO.md`, dan `README.md` **sudah memakai 8 label (0-7)**. Daftar label persis (dari `README.md`):

| No | Label | Nama Inggris/Ilmiah |
|---:|---|---|
| 0 | Padi sehat | Healthy leaf |
| 1 | Hawar daun bakteri | Bacterial Leaf Blight |
| 2 | Bercak cokelat | Brown Spot |
| 3 | Hawar pelepah | Sheath Blight |
| 4 | Tungro | Tungro |
| 5 | Bercak cokelat sempit | Narrow Brown Leaf Spot |
| 6 | Gambar tidak sesuai / gejala tidak dikenali | Out-of-scope / Unknown |
| 7 | Blas | Leaf Blast |

### 1.2 Dokumen perubahan & backup
- `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md`: **ADA** (13.281 byte, 2026-12-01 22:15).
- `docs/backup_20261201/`: **ADA**, berisi 4 file: `ANALISIS KEBUTUHAN SISTEM SIPADI.docx`, `README.md`, `REQUIREMENTS.txt`, `TODO.md`.

### 1.3 Status checklist TODO.md
- Item `[x]` di awal baris: **11**
- Item `[~]`: **0**
- Item `[ ]`: **35** (satu di antaranya, L47, secara teks berisi `[x]` tetapi checkbox masih `[ ]` — tidak konsisten)

Item yang **belum** (35):
- **Fase 1:** L12 konfirmasi scope & label; L13 definisi kelas 6/kebijakan hasil tidak pasti; L14 verifikasi lisensi dataset publik; L15 verifikasi pemetaan `data-gambar/Rice`; L16 sumber data kelas 2/3/5/6; L17 target kuantitatif evaluasi.
- **Fase 2:** L22 lengkapi label kosong + verifikasi Rice; L23 verifikasi lisensi; L24 copy final (catatan: copy final sebenarnya sudah ada di `dataset/`); L26 pemeriksaan near-dup/kebocoran augmentasi; L27 analisis ketidakseimbangan kelas; L28 dokumentasi domain shift.
- **Fase 3:** L31 pipeline 8 kelas; L32 transfer learning multi-backbone; L33 latih baseline & catat konfigurasi; L34 evaluasi per kelas + error kelas 6; L35 ambang operasional; L36 pilih model & ekspor artefak; L37 dokumentasi hasil/batasan.
- **Fase 4:** L40 skema model 8 kelas; L41 migrasi riwayat lama; L42 service inferensi `src/predict.py` 8 kelas; L43 UI hasil; L44 konten penyakit/CRUD admin; L45 validasi upload/logging; L46 review keamanan; L47 (sudah berjalan Cloudflare, tapi checkbox `[ ]`).
- **Fase 5:** L50 unit/integrasi; L51 uji data/model termasuk buram/non-daun; L52 uji performa; L53 kompatibilitas browser; L54 review konten pakar; L55 UAT; L56 perbarui README/dokumen; L57 verifikasi FR/NFR/DR.

---

## 2. Dataset Mentah (`data-gambar/`)

Total gambar: **15.476** file; MD5 unik: **15.301**; duplikat (extra): **175**.

| Folder | Gambar | Non-gambar | Subfolder augmentasi | Unik MD5 | Duplikat (extra) |
|---|---:|---:|---|---:|---:|
| Bacterial Leaf Blight | 978 | 0 | Ya (`augmented/Aug New Folder` 716) | 978 | 0 |
| Brown Spot | 356 | 0 | Tidak | 351 | 5 |
| Healthy Leaf | 252 | 0 | Tidak | 252 | 0 |
| Healthy _leaf | 1.372 | 0 | Ya (`aug` 601) | 1.372 | 0 |
| Rice | 1.328 | 0 | Ya (`augmented/Aug .` 743) | 1.328 | 0 |
| Rice Blast | 3.343 | 0 | Ya (`augmented/Aug .` 2.751) | 3.341 | 2 |
| RiceLeafBD A Field-Collected... | 0 | 1 (`RiceLeafBD.rar`, 21,6 MB) | Tidak | 0 | 0 |
| RiceLeafBD_Savar | 3.150 | 3 (PDF: DATASET DESCRIPTION, License, README) | Tidak ada folder aug | 3.147 | 3 |
| RiceLeafBD_Sylhet | 422 | 0 | Tidak | 356 | 66 |
| Tungro | 3.745 | 0 | Ya (`augmented/Aug .` 3.447) | 3.743 | 2 |
| Tungro Virus | 530 | 0 | Tidak | 514 | 16 |

Rincian Savar (per subfolder): Blast 720, Narrow_Brown_Spot 476, Normal_Leaf 834, Sheath_Blight 626, Tungro 494.

### 2.1 RiceLeafBD_Savar vs angka halaman dataset (2.545)
- Total file gambar: **3.150**; selisih dengan 2.545 = **605**.
- Yang bisa dijelaskan dari isi repo: **3** duplikat MD5 (Sheath_Blight: 626 file → 623 unik) dan **3** file non-gambar (PDF). **Tidak ada** file bernama "aug" (0); hanya 6 file berakhiran "- Copy".
- Jadi augmentasi/duplikat/non-gambar **tidak menjelaskan** selisih 605.
- **TIDAK DITEMUKAN** penjelasan definitif di dalam repo. Kemungkinan halaman dataset menghitung subset/split berbeda, tetapi isi `DATASET DESCRIPTION.pdf`/`README.pdf` tidak bisa dibaca (tidak ada pustaka PDF terpasang, dan instalasi dilarang saat audit).

### 2.2 Duplikat lintas folder
- **162 file** dalam **81 grup** MD5 identik muncul di lebih dari satu folder top-level.
- Contoh: `Healthy _leaf/orginal/leaf/20241114_150724.jpg` = `Tungro/orginal/20241114_150724.jpg`; `Brown Spot/...=...RiceLeafBD_Sylhet/Bacterial Leaf Blight/...`; `RiceLeafBD_Sylhet/Bacterial Leaf Blight/...(1).jpg` = `Tungro Virus/...`.
- Ini indikasi **konflik label sumber** (gambar identik diberi label berbeda). Skrip sudah menolak cross-label duplicate MD5 (lihat 2.3), tetapi sumber datanya perlu ditinjau.

### 2.3 Folder `data-gambar/Rice`
- **1328 file**: `orginal/rice` 585 + `augmented/Aug Rice` 743.
- Status pemetaan: **BELUM DIPETAKAN** — di `scripts/dataset_mapping.json` dan laporan berstatus `TBD`, dilewati saat sampling.

---

## 3. Pemetaan dan Skrip

### 3.1 Ringkasan `scripts/dataset_mapping.json` (folder sumber → label)
- `Healthy _leaf/orginal` → 0; `Healthy Leaf` → 0; `RiceLeafBD_Savar/.../Normal_Leaf` → 0
- `Bacterial Leaf Blight/orginal` → 1; `RiceLeafBD_Sylhet/Bacterial Leaf Blight` → 1
- `Brown Spot` → 2
- `RiceLeafBD_Savar/.../Sheath_Blight` → 3
- `Tungro/orginal` → 4; `Tungro Virus` → 4; `RiceLeafBD_Savar/.../Tungro` → 4
- `RiceLeafBD_Savar/.../Narrow_Brown_Spot` → 5
- `Rice Blast/orginal` → 7; `RiceLeafBD_Savar/.../Blast` → 7
- Folder `aug`, `augmented` → `EXCLUDE`; `Rice/orginal`, `Rice/augmented` → `TBD`; dataset lama 6 folder → `TBD/EXCLUDE`/tidak ditemukan.
- Lisensi semua sumber: **TBD**.

### 3.2 Kemampuan `scripts/prepare_dataset.py`
- **Deduplikasi:** ya. MD5 exact (cross-label duplicate dihapus dari semua label; within-label disisakan satu) + perceptual hash `imagehash.phash` (threshold persis default 0; laporan near-duplicate pada jarak ≤10). Bukti baris 488-577; laporan alasan penolakan: cross-label MD5 162, within-label phash 124, within-label MD5 94, cross-label phash 2.
- **Pengecualian augmentasi:** ya. `--include-augmented` default mati; jika diaktifkan skrip menolak (error) tanpa verifikasi asal; ada path-guard `/augmented/`, `/aug/`. Bukti baris 418-466.
- **Split tanpa kebocoran:** ya. `--group-split` mengelompokkan gambar mirip (union-find jarak phash ≤ near-dup-threshold) agar satu kelompok tidak terpecah; `check_split_leakage` membatalkan copy jika ada pasangan lintas split. Bukti baris 240-283, 394-409, 710-760; `reports/split_leakage.csv` hanya header (0 baris), `reports/materialisasi_dataset.md` menyatakan path/MD5/near-dup leakage = 0.

### 3.3 Hasil dry-run (dari artefak `reports/dataset_report.md`, Mode: DRY-RUN)
- Kandidat mapping 6.633; bersih 6.251; terpilih 500; ditolak 382.
- Jumlah sampel per label (dry-run): label 0=71, 1=72, 2=71, 3=72, 4=72, 5=71, **6=0**, 7=71.
- Pembagian (group-split, `reports/dataset_report.csv`): train 50/label untuk 0,1,2,3,4,5,7; val 11/label; test 10-11/label.

---

## 4. Folder `dataset/` (hasil penyalinan)

`dataset/` **ADA** dan terisi. Jumlah gambar per label:

| Label | Train | Val | Test | Total |
|---:|---:|---:|---:|---:|
| 0 | 50 | 11 | 10 | 71 |
| 1 | 50 | 11 | 11 | 72 |
| 2 | 50 | 11 | 10 | 71 |
| 3 | 50 | 11 | 11 | 72 |
| 4 | 50 | 11 | 11 | 72 |
| 5 | 50 | 11 | 10 | 71 |
| 6 | 0 | 0 | 0 | **0** |
| 7 | 50 | 11 | 10 | 71 |

- **Label kosong:** hanya **label 6** (0 gambar). Label **3 dan 5 sudah terisi** (berbeda dari TODO yang masih menyebut "label kosong 2,3,5,6").
- Manifest: 500 `selected`, 5.751 `not_selected`, 382 `rejected`.
- `reports/materialisasi_dataset.md`: PASS — count disk == manifest, missing 0, MD5 mismatch 0, leakage 0.

---

## 5. Model

### 5.1 File bobot
| Path | Ukuran | Modifikasi | Keterangan |
|---|---:|---|---|
| `models/best_model.pth` | 6.233.471 | 2026-12-01 23:44 | Model aktif (salinan seed43) |
| `models/seed42_best.pth` | 6.233.471 | 2026-12-01 23:38 | Kandidat seed |
| `models/seed43_best.pth` | 6.233.471 | 2026-12-01 23:44 | Kandidat seed |
| `models/seed44_best.pth` | 6.233.471 | 2026-12-02 00:03 | Kandidat seed |
| `models/smoke_best.pth` | 6.233.221 | 2026-12-01 23:29 | Smoke test |
| `artifacts/sipadi_efficientnet_b0.pt` | 16.355.617 | 2026-11-30 21:59 | **Lama** (EfficientNet, 5 kelas K1-K4+bukan_blas) |
| `artifacts/sipadi_efficientnet_b0_best.pt` | 16.357.127 | 2026-11-30 21:59 | **Lama** |

### 5.2 Arsitektur & jumlah kelas
- Aktif (`ml/config.py`): **MobileNetV3-Small**, `num_classes = 7`, `LABEL_IDS = [0,1,2,3,4,5,7]`. **Label 6 ditunda/tidak dilatih.**
- `models/class_names.json`: 7 entri (index 0..6 → label 0,1,2,3,4,5,7).
- **Bukan** U-Net dan **bukan** 4 kelas K1-K4 pada pipeline aktif. Namun artefak lama `artifacts/labels.json` masih 5 kelas (`K1_daun_sehat`, `K2_daun_gejala_blas`, `K3...`, `K4...`, `bukan_blas`) untuk EfficientNet.
- Notebook `notebooks/sipadi_blas_training.ipynb` masih memakai **EfficientNet-B0 + label K1-K4** (scope blas lama), belum diperbarui ke 8 kelas.

### 5.3 Skrip training/evaluasi
- `ml/train.py`, `ml/evaluate.py`, `ml/dataset.py`, `ml/model.py`, `ml/config.py`, `ml/predict.py`, `ml/utils.py` (2026-12-01).
- `ml/ood.py`, `ml/calibrate_ood.py` (2026-12-02, pra-audit).
- `scripts/prepare_dataset.py` (2026-12-01).
- Hasil evaluasi: model seed43 terpilih; test accuracy 0.7671, macro-F1 0.7556 (`reports/evaluasi_model.md`). Rata-rata 3 seed: acc 0.7443 ± 0.0233. Ini **7 kelas**, bukan 8.

---

## 6. Aplikasi Django

### 6.1 App, model, view, URL
- **App:** `core` (plus app bawaan Django: admin, auth, contenttypes, sessions, messages, staticfiles).
- **Model DB** (`core/models.py`): `Penyakit`, `Prediksi`, `UmpanBalik`.
- **View** (`core/views.py`): `home`, `identifikasi`, `hasil`, `kirim_umpan_balik` (POST), `riwayat`, `hapus_prediksi` (POST).
- **URL** (`core/urls.py` + `config/urls.py`):
  - `/` (home), `/identifikasi/`, `/hasil/<int:pk>/`, `/hasil/<int:pk>/umpan-balik/`, `/riwayat/`, `/riwayat/<int:pk>/hapus/`, `/admin/`.
- **Admin:** `Penyakit`, `Prediksi`, `UmpanBalik` terdaftar di `core/admin.py`.

### 6.2 Label pada kode inferensi
- Alur utama Django: `core.ml_loader` → `ml.predict` → **label 0,1,2,3,4,5,7** (7 kelas). Label 6 **tidak** dihasilkan model.
- Status `tidak_yakin` ditentukan dari confidence (HIGH 0.75 / LOW 0.50) + gerbang OOD/kualitas (pra-audit).
- `src/predict.py` (alur lama) masih memakai `artifacts/labels.json` **K1-K4/bukan_blas**; tidak dipakai alur utama.

### 6.3 Migrasi
- `core/migrations/`: `0001_initial`, `0002_seed_penyakit`, `0003_prediksi_ood_reasons_prediksi_quality_metrics`.
- `manage.py showmigrations`: **semua `[X]` diterapkan; tidak ada migrasi tertunda.** (Catatan: `0003` dibuat/diterapkan pada sesi pra-audit 2026-12-02 18:35.)

### 6.4 `config/settings.py` (ringkas)
- `DEBUG`: default **True** (`DJANGO_DEBUG`).
- `SECRET_KEY`: default dev `django-insecure-dev-only-change-me` (bisa via `DJANGO_SECRET_KEY`).
- `ALLOWED_HOSTS`: default `127.0.0.1,localhost,.trycloudflare.com` (via `DJANGO_ALLOWED_HOSTS`).
- `CSRF_TRUSTED_ORIGINS`: `https://*.trycloudflare.com`.
- Upload: `SIPADI_MAX_UPLOAD_BYTES` = 5 MB; `SIPADI_MAX_IMAGE_PIXELS` = 20.000.000.
- Format upload di kode (`core/services.py`): **JPEG, PNG, WEBP**.
- Threshold: `SIPADI_CONF_HIGH` = 0.75, `SIPADI_CONF_LOW` = 0.50.
- OOD (pra-audit): `SIPADI_OOD_ENABLED` = True, `SIPADI_OOD_CALIBRATION_PATH` = `models/ood_calibration.json`.

---

## 7. Git

- **TIDAK DITEMUKAN** folder `.git` di `D:\workshop\SIPADI`; `git status` gagal (`not a git repository`).
- Karena itu `git status`, 10 commit terakhir, dan daftar file berubah versi Git **TIDAK DITEMUKAN**. Daftar file berubah di bagian 8 disusun dari timestamp filesystem.

---

## 8. Daftar File Baru/Berubah (sejak 2026-12-01 00:00)

Ringkasan: **91 file non-media** dan **46 file media** (dikecualikan: venv `padi/`, `.git`, isi `data-gambar/`, `dataset/`, `__pycache__`).

### 8.1 Media (46 file)
- `media/predictions/2026/12/` = 42 file
- `media/uploads/` = 4 file

### 8.2 File non-media (urut waktu)
```text
2026-12-01 21:41  README.md
2026-12-01 21:49  TODO.md
2026-12-01 22:15  docs/PERUBAHAN_KEBUTUHAN_SIPADI.md
2026-12-01 22:52  scripts/dataset_mapping.json
2026-12-01 23:09  scripts/prepare_dataset.py
2026-12-01 23:13  reports/dataset_report.csv
2026-12-01 23:13  reports/dataset_report.md
2026-12-01 23:26  reports/near_duplicates.csv
2026-12-01 23:26  reports/split_leakage.csv
2026-12-01 23:26  reports/savar_name_patterns.json
2026-12-01 23:26  reports/cross_label_duplicates.csv
2026-12-01 23:26  reports/dataset_report_group_split.csv
2026-12-01 23:26  reports/dataset_report_group_split.md
2026-12-01 23:26  reports/materialisasi_dataset.md
2026-12-01 23:27  ml/__init__.py
2026-12-01 23:28  ml/dataset.py
2026-12-01 23:28  ml/model.py
2026-12-01 23:28  ml/utils.py
2026-12-01 23:29  ml/train.py
2026-12-01 23:29  reports/smoke_train_log.csv
2026-12-01 23:29  models/smoke_best.pth
2026-12-01 23:31  tests/test_mapping.py
2026-12-01 23:32  ml/evaluate.py
2026-12-01 23:32  reports/confusion_matrix_val.png
2026-12-01 23:32  reports/confusion_matrix_val.csv
2026-12-01 23:32  reports/misclassified_val.csv
2026-12-01 23:32  reports/per_class_metrics_val.csv
2026-12-01 23:32  reports/eval_val.json
2026-12-01 23:32  reports/smoke_eval_val.md
2026-12-01 23:38  models/seed42_best.pth
2026-12-01 23:38  reports/train_seed42.csv
2026-12-01 23:44  models/seed43_best.pth
2026-12-01 23:44  models/best_model.pth
2026-12-01 23:44  reports/train_seed43.csv
2026-12-01 23:44  reports/training_log.csv
2026-12-02 00:00  models/class_names.json
2026-12-02 00:03  models/seed44_best.pth
2026-12-02 00:03  reports/train_seed44.csv
2026-12-02 00:04  reports/eval_seed42_test.md
2026-12-02 00:04  reports/eval_seed42_test.json
2026-12-02 00:04  reports/per_class_seed42_test.csv
2026-12-02 00:04  reports/confusion_seed42_test.csv
2026-12-02 00:04  reports/misclassified_seed42_test.csv
2026-12-02 00:05  reports/eval_seed43_test.md
2026-12-02 00:05  reports/eval_seed43_test.json
2026-12-02 00:05  reports/per_class_seed43_test.csv
2026-12-02 00:05  reports/confusion_seed43_test.csv
2026-12-02 00:05  reports/misclassified_seed43_test.csv
2026-12-02 00:05  reports/confusion_matrix_test.png
2026-12-02 00:05  reports/confusion_matrix_test.csv
2026-12-02 00:05  reports/misclassified_test.csv
2026-12-02 00:05  reports/per_class_metrics_test.csv
2026-12-02 00:05  reports/eval_test.json
2026-12-02 00:05  reports/eval_seed44_test.md
2026-12-02 00:05  reports/eval_seed44_test.json
2026-12-02 00:05  reports/per_class_seed44_test.csv
2026-12-02 00:05  reports/confusion_seed44_test.csv
2026-12-02 00:05  reports/misclassified_seed44_test.csv
2026-12-02 00:05  reports/training_curves.png
2026-12-02 00:06  reports/evaluasi_model.md
2026-12-02 00:07  docs/pelatihan_model.md
2026-12-02 00:07  REQUIREMENTS.txt
2026-12-02 00:38  reports/ui_sebelum/README.md
2026-12-02 00:46  core/forms.py
2026-12-02 00:46  core/urls.py
2026-12-02 00:47  core/admin.py
2026-12-02 00:47  core/templates/core/base.html
2026-12-02 00:48  core/templates/core/identifikasi.html
2026-12-02 00:48  core/templates/core/riwayat.html
2026-12-02 00:49  core/templates/core/home.html
2026-12-02 00:49  core/static/core/style.css
2026-12-02 00:49  core/migrations/0001_initial.py
2026-12-02 00:50  core/migrations/0002_seed_penyakit.py
2026-12-02 00:50  db.sqlite3.bak_tahap4_20261202_005440
2026-12-02 00:50  reports/konten_perlu_verifikasi.md
2026-12-02 00:58  docs/integrasi_django.md
2026-12-02 18:33  ml/ood.py                         (pra-audit)
2026-12-02 18:33  ml/config.py                     (pra-audit)
2026-12-02 18:33  ml/predict.py                    (pra-audit)
2026-12-02 18:34  ml/calibrate_ood.py              (pra-audit)
2026-12-02 18:34  models/ood_calibration.json      (pra-audit)
2026-12-02 18:34  config/settings.py               (pra-audit)
2026-12-02 18:34  core/ml_loader.py                (pra-audit)
2026-12-02 18:34  core/services.py                 (pra-audit)
2026-12-02 18:35  core/models.py                   (pra-audit)
2026-12-02 18:35  core/views.py                    (pra-audit)
2026-12-02 18:35  core/templates/core/hasil.html   (pra-audit)
2026-12-02 18:35  core/migrations/0003_prediksi_ood_reasons_prediksi_quality_metrics.py (pra-audit)
2026-12-02 18:35  core/tests.py                    (pra-audit)
2026-12-02 18:35  tests/test_ood.py                (pra-audit)
2026-12-02 18:36  db.sqlite3                       (pra-audit)
```

---

## Temuan Janggal / Konflik

1. **TODO.md basi.** Banyak item Fase 3-4 (training, evaluasi, UI, DB, inferensi) masih `[ ]` padahal sudah ada bukti implementasi (`models/best_model.pth`, `reports/evaluasi_model.md`, `core/*`, migrasi). L47 berisi `[x]` tetapi checkbox-nya `[ ]`.
2. **Dokumen menyatakan "8 kelas", tetapi model aktif 7 kelas.** `ml/config.py` memakai `LABEL_IDS=[0,1,2,3,4,5,7]`, `num_classes=7`; label 6 tidak dilatih dan tidak punya data.
3. **README/REQUIREMENTS status usang.** `README.md` menyatakan "Kode aplikasi, model, database, dan konfigurasi belum diubah" dan `dataset/` hanya manifest; `REQUIREMENTS.txt` menyatakan "belum implementasi kode/model". Kenyataannya model sudah dilatih, dataset sudah dimaterialisasi, dan Django sudah terintegrasi.
4. **Threshold berbeda.** `REQUIREMENTS.txt` (AR-04) menyebut ambang awal 0,70 configurable; implementasi Django memakai HIGH 0,75 / LOW 0,50; `ml/config.py` default 0,70. Perlu satu sumber kebenaran.
5. **Format upload berbeda.** REQUIREMENTS menyebut JPG/JPEG/PNG; kode menerima JPEG/PNG/**WEBP**.
6. **Artefak/notebook lama masih tertinggal.** `artifacts/*` (EfficientNet 5 kelas K1-K4+bukan_blas) dan `notebooks/sipadi_blas_training.ipynb` (K1-K4) belum diselaraskan; berpotensi membingungkan.
7. **Data label 6 kosong.** `dataset/*/6` = 0; `data-gambar` tidak punya sumber "non-padi" yang terverifikasi. (Di pra-audit sudah ditambah gerbang OOD berbasis confidence/energy/kualitas, bukan model kelas 6 terlatih.)
8. **Konflik label sumber.** 81 grup MD5 identik berada di label berbeda (mis. Healthy _leaf vs Tungro; Brown Spot vs Sylhet BLB; Tungro Virus vs Sylhet BLB). Skrip sudah menolak cross-label duplicate (162 file), tetapi akar masalah pelabelan sumber perlu ditinjau.
9. **Selisih Savar 605 tidak terjelaskan.** 3.150 file vs 2.545 di halaman dataset; augmentasi=0, duplikat MD5=3, non-gambar=3. Penjelasan definitif TIDAK DITEMUKAN (PDF tidak terbaca).
10. **`data-gambar/Rice` belum dipetakan** (1.328 file; 585 original + 743 augmented), masih TBD/EXCLUDE.
11. **Dataset lama 6 folder hilang.** `data-gambar/labels.csv` dan `dataset_mapping.json` merujuk folder (`daun sehat`, `bukan penyakit blas`, `daun gejala blas`, `batang*`) yang **TIDAK DITEMUKAN** di workspace.
12. **Semua lisensi dataset berstatus TBD** (`g7tcwvshff`, `kx9rx8p2mz`, `sjkptpgv79`, UCI 486). Belum aman untuk klaim penggunaan/publikasi.
13. **README/TODO menyebut label 2,3,5 kosong**, padahal di `dataset/` label 2=71, 3=72, 5=71 gambar.
14. **Tidak ada version control.** Proyek bukan repo Git, sehingga tidak ada riwayat/rollback.
15. **Status pengujian pasca-OOD tidak diverifikasi.** Run terakhir 12 test Django lulus (sebelum perubahan OOD pra-audit). Test tidak dijalankan saat audit karena menulis file media (melanggar read-only).

---

## Pertanyaan Terbuka yang Perlu Keputusan Manusia

1. Apakah target rilis benar-benar **8 kelas** (termasuk label 6 terlatih), atau cukup 7 kelas + gerbang OOD? Ini menentukan apakah perlu data negatif dan retraining.
2. Dari mana **data label 6** diambil (non-padi, buram, gejala luar daftar)? Apakah `data-gambar/Rice` (585 original) dipakai sebagai "gejala tidak dikenali", atau tetap TBD?
3. Apakah angka **2.545 vs 3.150** untuk Savar perlu dikonfirmasi ke sumber dataset sebelum data dipakai?
4. Bagaimana kebijakan untuk **gambar identik dengan label berbeda** (81 grup lintas folder)?
5. Ambang operasional final: **0,70** (requirement) atau **0,75/0,50** (implementasi)? Apakah WebP tetap diizinkan?
6. Apakah lisensi kelima sumber dataset sudah diverifikasi untuk penggunaan/publikasi?
7. Apakah folder dataset lama 6 folder akan dicari/diarsipkan, atau dinyatakan tidak dipakai?
8. Apakah proyek akan dijadikan repo Git (dan artefak besar dikelola via LFS/storage)?

---

## Rekomendasi Satu Langkah Berikutnya (paling logis)

**Sinkronkan dokumentasi dengan kondisi aktual lebih dulu (read-only friendly):** perbarui `TODO.md`, `README.md`, dan status `REQUIREMENTS.txt` agar mencerminkan bahwa Fase 2 (sebagian), Fase 3 (7 kelas + evaluasi), dan Fase 4 (Django terintegrasi) sudah berjalan, tandai label 3/5 sudah terisi, serta catat label 6 masih 0 data dan OOD gate sebagai solusi sementara. Setelah dokumen konsisten, lanjutkan ke keputusan data label 6 (pertanyaan #1-#3) sebelum retraining 8 kelas.
