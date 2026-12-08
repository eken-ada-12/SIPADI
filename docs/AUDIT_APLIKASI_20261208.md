# Audit Aplikasi SIPADI

- Tanggal audit: 2026-12-08
- Ruang lingkup: audit teknis read-only pada workspace `D:\workshop\SIPADI`
- Mode: baca saja (tidak mengubah kode/data), kecuali pembuatan laporan ini
- Pengecualian scan: `padi\`, `__pycache__`, isi gambar `data-gambar/`, `dataset/`, `dataset_v2/`, `media/` (hanya hitung ringkas)
- Catatan: nilai secret (SECRET_KEY/password) tidak ditampilkan.

## A. Ringkasan Eksekutif

1. Aplikasi Django (`config` + app `core`) terintegrasi end-to-end dengan pipeline ML PyTorch untuk identifikasi 3 foto. Bukti: `config/urls.py:20-26`, `core/urls.py:7-14`, `core/views.py:167-257`, `ml/predict.py:29-96`, `ml/multifoto.py:39-149`.
2. Model aktif: MobileNetV3-Small, 7 kelas terlatih (0,1,2,3,4,5,7). Label 6 bukan kelas model; muncul sebagai status "tidak yakin/perlu foto ulang" via OOD/ambang/validasi. Bukti: `ml/config.py:9-21`, `models/class_names.json`, `ml/ood.py:112-153`, `core/services.py:42-67`.
3. Test otomatis lulus: `DJANGO_DEBUG=True .\padi\Scripts\python.exe manage.py test` -> 23 test, OK (3.304s). Bukti: output eksekusi 2026-12-08.
4. Hardening dasar ada: `DEBUG` default False, `SECRET_KEY` wajib dari env saat DEBUG False/non-test, CSRF aktif, cookie secure/nosniff/X-Frame-Options saat DEBUG False. Bukti: `config/settings.py:44-83`.
5. Reproducibility lingkungan bermasalah: venv Python 3.14.4; paket aktual Django 6.1.4/torch 2.15.0+cpu/torchvision 0.29.2+cpu/numpy 2.5.5/pillow 12.2.0/imagehash 4.3.2/PyWavelets 1.9.0. Dokumen `REQUIREMENTS.txt` (7.3A) menyebut Django 5.x dan tidak mencantumkan PyWavelets. Bukti: `pip freeze`, `REQUIREMENTS.txt:148-160` (isi historis yang diberikan pengguna).
6. File dependensi instalasi tidak konsisten: `requirements.txt` (huruf kecil) dan `REQUIREMENTS.txt` (huruf besar) **tidak ada di root** saat audit; README masih menginstruksikan `pip install -r requirements.txt`. Bukti: listing root, `Test-Path` keduanya False, `README.md:78-88`.
7. Evaluasi model aktif (seed43, test, 7 kelas): accuracy 0.7671, macro-F1 0.7556. Kelas terlemah NBS (recall 0.40, F1 0.533). Bukti: `reports/evaluasi_model.md`, `reports/per_class_seed43_test.csv`.
8. Pasangan salah klasifikasi utama (seed43 test): NBS->Sehat 2, NBS->Sheath 2, NBS->Tungro 1, NBS->Blas 1, BLB->Blas 2, Sehat->Tungro 2. Fokus 2<->5 dan 1<->3 = 0 pada test kecil ini. Bukti: `reports/confusion_seed43_test.csv`.
9. Konten penyakit DB (7 label 0-5,7) lengkap tapi semua `draft` dan sumber rujukan masih "perlu dicek"/belum verifikasi pakar. Bukti: query ORM `Penyakit`, `core/migrations/0002_seed_penyakit.py`, `reports/konten_perlu_verifikasi.md`.
10. Risiko operasional tersisa: media/static production belum tertangani penuh saat DEBUG False, tidak ada throttling upload inferensi, kalibrasi OOD fallback diam-diam jika file hilang, artefak deprecated lama masih ada. Bukti: `config/urls.py:25-26`, `ml/ood.py:24-47`, `src/predict.py`, `.gitignore`.

## B. Hasil Audit

### 1. Struktur Proyek

Pohon (maks 3 level, exclude `padi/`, `__pycache__/`, isi `data-gambar/`, `dataset/`, `dataset_v2/`, `.git`):

```text
SIPADI/
  .gitignore
  db.sqlite3
  db.sqlite3.bak_tahap4_20261202_005440
  manage.py
  README.md
  TODO.md
  artifacts/
    eval_predictions.csv
    labels.json
  config/
    __init__.py  asgi.py  settings.py  urls.py  wsgi.py
  core/
    __init__.py admin.py apps.py forms.py ml_loader.py models.py services.py tests.py urls.py views.py
    migrations/
      0001_initial.py
      0002_seed_penyakit.py
      0003_prediksi_ood_reasons_prediksi_quality_metrics.py
      0004_prediksi_analysis_meta_prediksi_jumlah_foto_and_more.py
      __init__.py
    static/core/ (padi-leaf.svg, style.css)
    templates/core/ (base.html, hasil.html, home.html, identifikasi.html, riwayat.html)
  DATA KEBUTUHAN/ (ANALISIS KEBUTUHAN SISTEM SIPADI.docx, ~$...docx)
  docs/ (AUDIT_STATUS/KEPUTUSAN/PELATIHAN/PERUBAHAN + backup_20261201/1202/1202_savar/1203_dedup/2026-12-04_multifoto)
  media/predictions/2026/12/
  ml/ (__init__, calibrate_ood, config, dataset, evaluate, model, multifoto, ood, predict, train, utils)
  models/ (best_model.pth, class_names.json, ood_calibration.json, seed42/43/44_best.pth, smoke_best.pth, v2/*)
  notebooks/sipadi_blas_training.ipynb
  reports/ (evaluasi_model, confusion/per-class/misclassified seed42-44, audit_savar, materialisasi, v2/*)
  scripts/ (calibrate_v2.py, dataset_mapping.json, evaluate_v2.py, prepare_dataset.py, retrain_v2.py, summarize_v2.py)
  src/predict.py
  tests/ (test_mapping.py, test_ood.py)
```

App Django: `core` terdaftar di `config/settings.py:89-97`; `core/apps.py:4-5`.

Ukuran/count ringkas:

| Item | Nilai | Bukti |
|---|---:|---|
| `models/best_model.pth` | 5.94 MB | listing models |
| `models/seed42/43/44_best.pth`, `smoke_best.pth` | 5.94 MB masing-masing | listing models |
| `models/v2/*.pth` (best+3 seed) | 5.94 MB masing-masing | listing models/v2 |
| `dataset/` | 54.85 MB, 500 file total (train 350, val 77, test 73) | count PowerShell |
| `dataset_v2/` | 55.90 MB | count PowerShell |
| `db.sqlite3` | 196,608 bytes | listing root |

### 2. Lingkungan

| Item | Hasil | Bukti |
|---|---|---|
| Python venv | Python 3.14.4 | `.\padi\Scripts\python.exe --version` |
| Django | 6.1.4 | `pip freeze` |
| torch / torchvision | 2.15.0+cpu / 0.29.2+cpu | `pip freeze` |
| numpy | 2.5.5 | `pip freeze` |
| Pillow | 12.2.0 | `pip freeze` (`pillow==12.2.0`) |
| imagehash | 4.3.2 | `pip freeze` (`ImageHash==4.3.2`) |
| scikit-learn | 1.9.1 | `pip freeze` |
| pandas | 3.1.2 | `pip freeze` |
| matplotlib | 3.11.2 | `pip freeze` |
| PyWavelets | 1.9.0 | `pip freeze` |
| `requirements.txt` (huruf kecil) | TIDAK ADA di root saat audit | listing root / `Test-Path` False |
| `REQUIREMENTS.txt` (dokumen) | TIDAK ADA di root saat audit | listing root / `Test-Path` False |

Ketidakcocokan dengan `REQUIREMENTS.txt` bagian 7.3A (dokumen historis yang diberikan pengguna):
- Dokumen 7.3A menyebut Django 5.x; aktual Django 6.1.4.
- Dokumen 7.3A tidak mencantumkan PyWavelets 1.9.0; aktual terpasang.
- Versi torch/torchvision/numpy/pandas/sklearn/matplotlib/pillow/imagehash cocok dengan 7.3A.
- `README.md:78-86` menginstruksikan `pip install -r requirements.txt`, tetapi file tersebut tidak ada.

### 3. Konfigurasi (`config/settings.py`)

| Aspek | Nilai/Perilaku | Bukti |
|---|---|---|
| DEBUG | Default False, dari env `DJANGO_DEBUG` | `settings.py:44-45` |
| SECRET_KEY | Wajib dari env saat DEBUG False dan bukan test; kosong -> `ImproperlyConfigured`. Fallback dev/test-only saat DEBUG/test | `settings.py:47-57` |
| ALLOWED_HOSTS | Env `DJANGO_ALLOWED_HOSTS`, default `127.0.0.1,localhost,.trycloudflare.com` | `settings.py:59-65` |
| CSRF_TRUSTED_ORIGINS | Env, default `https://*.trycloudflare.com` | `settings.py:66-72` |
| Security saat DEBUG False | `SECURE_CONTENT_TYPE_NOSNIFF=True`, `SESSION_COOKIE_SECURE=True`, `CSRF_COOKIE_SECURE=True`, `X_FRAME_OPTIONS="DENY"` | `settings.py:75-80` |
| HSTS/SSL redirect/proxy | Tidak diset eksplisit | tidak ditemukan |
| DATABASES | SQLite `BASE_DIR/db.sqlite3` | `settings.py:134-139` |
| STATIC | `STATIC_URL='static/'`, `STATICFILES_DIRS` kondisional | `settings.py:168-170` |
| MEDIA | `MEDIA_URL='media/'`, `MEDIA_ROOT=BASE_DIR/'media'` | `settings.py:172-173` |
| Route media | Hanya saat `DEBUG=True` | `config/urls.py:25-26` |
| Batas request body | `DATA_UPLOAD_MAX_MEMORY_SIZE=20MB`, `FILE_UPLOAD_MAX_MEMORY_SIZE=6MB` | `settings.py:175-176` |
| SIPADI_CONF_HIGH | default 0.75 | `settings.py:179` |
| SIPADI_CONF_LOW | default 0.50 | `settings.py:180` |
| SIPADI_MAX_UPLOAD_BYTES | default 5 MB/foto | `settings.py:181` |
| SIPADI_MAX_IMAGE_PIXELS | default 20,000,000 | `settings.py:182` |
| SIPADI_TOP_K | default 3 | `settings.py:183` |
| SIPADI_MODEL_PATH | default `models/best_model.pth` | `settings.py:184` |
| SIPADI_TORCH_THREADS | default 2 | `settings.py:185` |
| SIPADI_OOD_ENABLED | default True | `settings.py:186` |
| SIPADI_OOD_CALIBRATION_PATH | default `models/ood_calibration.json` | `settings.py:187-189` |
| Logging | console untuk `core.ml_loader`, `core.views` | `settings.py:191-199` |
| `.env` loader | custom `_load_dotenv`, `os.environ.setdefault` | `settings.py:23-40` |

### 4. Model Data

`core/models.py`:

| Model | Field/Relasi | Bukti |
|---|---|---|
| `Penyakit` | `label_id` unique, `nama`, `nama_en`, `deskripsi`, `gejala`, `saran_penanganan_umum`, `sumber_rujukan`, `status_verifikasi` (`draft/verified`, default draft), timestamps; property `is_draft` | `models.py:5-36` |
| `Prediksi` | FK `user` nullable SET_NULL, `session_key`, `gambar` ImageField, `created_at`, `label_id_hasil` nullable, `confidence`, `top_k` JSON list, `status` (`normal/kemungkinan/tidak_yakin`), `threshold_high/low`, `model_version`, `inference_ms`, `ood_reasons` JSON list, `quality_metrics` JSON dict, `jumlah_foto` default 1, `analysis_meta` JSON dict; indexes status/label/model_version | `models.py:39-74` |
| `PrediksiFoto` | FK `prediksi` CASCADE related `fotos`, `urutan`, `foto`, `label_id_hasil`, `confidence`, `top_k`, `probabilities`, `status`, `is_used`, `ood_reasons`, `quality_metrics`, `model_version`, `inference_ms`, `created_at`; unique (`prediksi`,`urutan`) | `models.py:77-102` |
| `UmpanBalik` | OneToOne `prediksi`, `hasil_sesuai` (`ya/tidak/tidak_tahu`), `label_koreksi` nullable, `catatan`, `created_at` | `models.py:105-123` |

Migrasi: `0001_initial` (tabel+index), `0002_seed_penyakit` (seed 7 label 0-5,7 draft), `0003` tambah `ood_reasons`/`quality_metrics`, `0004` tambah `analysis_meta`/`jumlah_foto`/`PrediksiFoto`.

Isi field analisis:
- `analysis_meta`: `needs_retake`, `inconsistent`, `valid_count`, `photo_count`, `weights` (dari `ml/multifoto.py:80-149`, disimpan `core/views.py:244-254`).
- `ood_reasons`: alasan OOD/kualitas (`ml/ood.py:129-152`) + alasan agregasi (`ml/multifoto.py:65-147`), mis. blur/gelap/terang/warna non-daun/low energy/uncertain/probabilitas tidak lengkap/foto tidak dipakai/hasil tidak konsisten/perlu foto ulang.

### 5. Alur Request

```text
Browser
  -> config/urls.py: path('admin/', admin.site.urls), path('', include('core.urls'))
     -> core/urls.py
        GET  /                         -> views.home
        GET  /identifikasi/            -> views.identifikasi (form kosong)
        POST /identifikasi/            -> views.identifikasi
             - jika ada foto_1..3: _identifikasi_multifoto
             - elif ada field legacy image: _identifikasi_single
             - else error "Silakan pilih 3 foto..."

_identifikasi_multifoto (views.py:167-257)
  -> IdentifikasiForm validasi field wajib
  -> cek duplikat SHA-256 antar slot (services.file_sha256)
  -> validate_and_clean_upload per foto (size/content-type/PIL verify+load/format/pixels/re-encode EXIF stripped)
  -> buat Prediksi awal (tidak_yakin) + simpan foto1 sebagai Prediksi.gambar
  -> loop 3 foto:
       simpan PrediksiFoto (foto1 pakai gambar utama)
       core.ml_loader.predict_image(path, top_k)
         -> get_predictor() singleton (lock, torch threads, load model once)
         -> ml.predict.Predictor.predict()
              PIL RGB -> resize 224 -> normalize ImageNet
              model forward -> softmax/top-k
              ood.assess_ood(scores, image_quality_metrics) + threshold
         -> tambah inference_ms/model_version
       _save_photo_result() ke PrediksiFoto
  -> ml.multifoto.combine_photo_results(results, high, low)
  -> simpan hasil gabungan ke Prediksi (status/confidence/top_k/ood_reasons/analysis_meta/quality summary)
  -> redirect core:hasil

_identifikasi_single (views.py:118-164, fallback legacy)
  -> validate_and_clean_upload -> simpan Prediksi 1 foto -> predict_image -> status_from_result -> redirect hasil

GET /hasil/<pk>/ (views.py:283-328)
  -> ownership check
  -> load peta Penyakit, top_items, photos, status label, form umpan balik
  -> render hasil.html

POST /hasil/<pk>/umpan-balik/ (views.py:331-344)
  -> ownership check -> UmpanBalikForm save -> redirect hasil

GET /riwayat/ (views.py:347-370)
  -> filter by user atau session_key anonim -> prefetch fotos -> render

POST /riwayat/<pk>/hapus/ (views.py:373-385)
  -> ownership check -> hapus file PrediksiFoto + Prediksi.gambar -> delete row
```

### 6. Pipeline ML

#### 6.1 Lokasi label/kelas

Sumber: `ml/config.py:9-21`, `models/class_names.json`, `scripts/dataset_mapping.json`.

| index model | label_id | Nama | Ada di output model? |
|---:|---:|---|---|
| 0 | 0 | Padi sehat | Ya |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | Ya |
| 2 | 2 | Bercak cokelat (Brown Spot) | Ya |
| 3 | 3 | Hawar pelepah (Sheath Blight) | Ya |
| 4 | 4 | Tungro | Ya |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | Ya |
| 6 | 7 | Blas (Leaf Blast) | Ya |
| - | 6 | Gambar tidak sesuai / gejala tidak dikenali | Tidak (status hasil OOD/ambang; bukan kelas terlatih) |

#### 6.2 Arsitektur, input, preprocessing, bobot

- Arsitektur: MobileNetV3-Small (`torchvision.models.mobilenet_v3_small`), classifier akhir `Linear(in_features, 7)`. Bukti: `ml/model.py:9-16`.
- Input: RGB 224x224. Bukti: `ml/config.py:38,73-79`, `ml/dataset.py:64-79`.
- Preprocess inferensi/eval: resize 224, ToTensor, normalize ImageNet mean/std. Bukti: `ml/predict.py:47-51`.
- Bobot: dimuat via `torch.load(..., weights_only=False)` ke `model_state_dict`; model `eval()`. Bukti: `ml/predict.py:39-43`.
- Loader Django: singleton + thread lock, set `torch.set_num_threads`; hitung `model_version` dari hash SHA-256 prefix file. Bukti: `core/ml_loader.py:19-79`.

#### 6.3 Logika multifoto (`ml/multifoto.py`)

- Foto dipakai jika `is_used` true (default) dan tidak OOD. `multifoto.py:26-30`.
- Probabilitas harus lengkap 7 nilai; dinormalisasi. `multifoto.py:19-36,96-110`.
- <2 foto valid => `tidak_yakin`, `needs_retake=True`, top_k kosong. `multifoto.py:55-88`.
- Gabungan = rata-rata bobot sama dari probabilitas foto valid (belum bobot kualitas). `multifoto.py:111-119`.
- `inconsistent=True` bila label top-1 foto valid berbeda dan confidence masing-masing > LOW; status dipaksa `tidak_yakin`, `label_id=None`. `multifoto.py:122-141`.
- Status: `normal` >= HIGH, `kemungkinan` >= LOW, selainnya `tidak_yakin`. `multifoto.py:125-147`.

#### 6.4 OOD/kualitas (`ml/ood.py`) dan kalibrasi

Metode: rule-based OOD gate + quality gate (bukan Mahalanobis).
- Skor logits: `energy=logsumexp`, `entropy` softmax, `max_prob`, `margin` top1-top2. `ood.py:40-61`.
- Kualitas gambar: `sharpness` variansi Laplacian (grayscale, max side 512), `brightness` mean grayscale, `green_fraction` fraksi piksel `2G-R-B > 20`. `ood.py:64-109`.
- Aturan OOD: energy rendah, entropy tinggi/max_prob rendah, blur, terlalu gelap/terang, green_fraction rendah. `ood.py:112-153`.
- `models/ood_calibration.json`: version 1, generated 2026-12-03T02:34:13+00:00, model `best_model.pth`, split `val`, n_images 77. Threshold: energy_min 2.1357, entropy_max 1.6168, maxprob_min 0.3035, sharpness_min 12.2474, brightness_min 25, brightness_max 245, green_fraction_min 0.02.
- Data kalibrasi: `ml/calibrate_ood.py` mengumpulkan skor/metric dari split val dan mengambil persentil (`calibrate()` sekitar baris 24-89).
- Hasil menjadi label 6/tidak yakin: `core/services.py:42-51` memaksa `status_from_result` ke `tidak_yakin` jika `ood_reasons/is_ood`; `ml/predict.py:84-95` menandai `is_unknown`; `views` menyimpan `label_id_hasil=None` saat tidak yakin. Gabungan juga bisa memaksa retake/inconsistent.

### 7. Data dan Evaluasi

Dataset (`dataset/`): 500 gambar.

| Split | 0 | 1 | 2 | 3 | 4 | 5 | 7 | Total |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| train | 50 | 50 | 50 | 50 | 50 | 50 | 50 | 350 |
| val | 11 | 11 | 11 | 11 | 11 | 11 | 11 | 77 |
| test | 10 | 11 | 10 | 11 | 11 | 10 | 10 | 73 |
| total | 71 | 72 | 71 | 72 | 72 | 71 | 71 | 500 |

Evaluasi (`reports/evaluasi_model.md`, `reports/eval_seed43_test.json`):
- Seed43 test (model final): Accuracy 0.7671, Macro-F1 0.7556, Weighted-F1 0.7567.
- Mean 3 seed: Accuracy 0.7443 ± 0.0233, Macro-F1 0.7350 ± 0.0268.

Per kelas (seed43 test):

| label | precision | recall | f1 | support |
|---|---:|---:|---:|---:|
| 0 Sehat | 0.7000 | 0.7000 | 0.7000 | 10 |
| 1 BLB | 0.8889 | 0.7273 | 0.8000 | 11 |
| 2 Brown Spot | 0.9091 | 1.0000 | 0.9524 | 10 |
| 3 Sheath Blight | 0.7333 | 1.0000 | 0.8462 | 11 |
| 4 Tungro | 0.6667 | 0.7273 | 0.6957 | 11 |
| 5 NBS | 0.8000 | 0.4000 | 0.5333 | 10 |
| 7 Blas | 0.7273 | 0.8000 | 0.7619 | 10 |

Pasangan paling sering tertukar (confusion seed43 test, count>0): 5->0 (2), 5->3 (2), 0->4 (2), 1->7 (2), lalu 0->5,1->4,4->0,4->1,4->2,5->4,5->7,7->0,7->1 masing-masing 1. Pasangan fokus 2<->5 dan 1<->3 tidak tertukar pada test ini (sampel kecil).

### 8. Konten Penyakit

Sumber: `core/migrations/0002_seed_penyakit.py`, query ORM ke DB aktif.

| label_id | Nama | status_verifikasi | Field kosong? |
|---:|---|---|---|
| 0 | Padi sehat | draft | Tidak (deskripsi/gejala/saran/sumber terisi) |
| 1 | Hawar daun bakteri (Bacterial Leaf Blight) | draft | Tidak |
| 2 | Bercak cokelat (Brown Spot) | draft | Tidak |
| 3 | Hawar pelepah (Sheath Blight) | draft | Tidak |
| 4 | Tungro | draft | Tidak |
| 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | draft | Tidak |
| 7 | Blas (Leaf Blast) | draft | Tidak |

Catatan: semua sumber rujukan memuat "sumber perlu dicek"; tidak ada label 6 di tabel Penyakit.

### 9. Pengujian

Perintah dijalankan:
- ` $env:DJANGO_DEBUG='True'; .\padi\Scripts\python.exe manage.py test`

Hasil:
- `Found 23 test(s).`
- `Ran 23 tests in 3.304s`
- `OK`
- DB test dibuat/dihancurkan normal.

Cakupan test yang ada: halaman dasar, mapping label, validasi upload (besar/fake/exif strip), status normal/kemungkinan/tidak_yakin/OOD, feedback, logika multifoto, view multifoto simpan 3 foto + hasil + detail, OOD utilities, mapping class_names.

Belum diuji (berdasarkan audit kode test): riwayat list/hapus endpoint langsung, isolasi ownership session/user secara eksplisit, admin auth/CSRF flow, browser/mobile, performa, endpoint static/media mode DEBUG False, perilaku saat model/calibration file hilang, inferensi nyata semua kelas contoh dataset, rate limiting/abuse.

### 10. Verifikasi REQUIREMENTS.txt

Verifikasi terhadap isi REQUIREMENTS/TODO/README yang tersedia:

| ID | Status dokumen | Hasil verifikasi | Bukti singkat |
|---|---|---|---|
| FR-01 | SEBAGIAN | SESUAI | `templates/core/home.html`, views home |
| FR-02 | TERPENUHI | SESUAI | `forms.py:5-22`, `views.py:259-276` |
| FR-03 | TERPENUHI | SESUAI | `services.py:70-139`, `views.py:181-205` |
| FR-04 | TERPENUHI/SEBAGIAN | SESUAI | `ml/predict.py`, `ml/multifoto.py`, `views.py:224-243` |
| FR-05 | TERPENUHI | SESUAI | `templates/core/hasil.html` |
| FR-06 | SEBAGIAN | SESUAI | `Penyakit`+seed+admin; konten draft |
| FR-07 | TERPENUHI | SESUAI | `ml/ood.py`, `ml/multifoto.py`, `services.py:58-67` |
| FR-08 | SEBAGIAN | TIDAK DAPAT DIPASTIKAN penuh | saran umum ada; review pakar belum |
| FR-09 | TERPENUHI | SESUAI | `core/admin.py` |
| FR-10 | TERPENUHI | SESUAI | riwayat/hapus/feedback/foto terkait |
| FR-11 | TERPENUHI | SESUAI | logging + pesan error ramah |
| FR-12 | TERPENUHI | SESUAI | env settings SIPADI_* |
| NFR-01 | SEBAGIAN | SESUAI | Bootstrap UI ada, belum uji device |
| NFR-02 | BELUM | SESUAI | belum benchmark |
| NFR-03 | BELUM | SESUAI | belum uji browser |
| NFR-04 | SEBAGIAN | SESUAI | hardening dasar ada, deploy belum diuji |
| NFR-05 | SEBAGIAN | SESUAI | logging ada, cakupan uji terbatas |
| NFR-06 | SEBAGIAN | SESUAI | modular + 23 test pass |
| NFR-07 | SEBAGIAN | SESUAI | evaluasi 7 kelas ada |
| NFR-08 | SEBAGIAN | SESUAI | lisensi sumber TBD |
| NFR-09 | TERPENUHI | SESUAI | top-3/confidence/disclaimer |
| DR-01 | SEBAGIAN | SESUAI | label 6 status hasil, 7 kelas model |
| DR-02 | SEBAGIAN | SESUAI | dataset 500, label 6 kosong |
| DR-03 | TERPENUHI/SEBAGIAN | SESUAI | leakage report 0; review manual terbuka |
| DR-04 | SEBAGIAN | SESUAI | mapping ada, lisensi TBD |
| DR-05 | SEBAGIAN | SESUAI | augmentasi train ada |
| DR-06 | SEBAGIAN | SESUAI | OOD gate, data label 6 belum ada |
| DR-07 | BELUM | SESUAI | data lokal belum ada |
| DR-08 | SEBAGIAN | SESUAI | 500 sampel 7 label |
| DR-09 | TERPENUHI/SEBAGIAN | TIDAK DAPAT DIPASTIKAN penuh | butuh audit skrip detail/eksekusi historis |
| DR-10 | TERPENUHI | TIDAK DAPAT DIPASTIKAN penuh | klaim dokumen; butuh audit skrip detail |
| AR-01 | TERPENUHI/SEBAGIAN | SESUAI | MobileNetV3-Small aktif |
| AR-02 | SEBAGIAN | SESUAI | 3 seed, bukan multi-backbone |
| AR-03 | TERPENUHI | SESUAI | bukan U-Net |
| AR-04 | TERPENUHI | SESUAI | threshold+OOD configurable |
| AR-05 | TERPENUHI | SESUAI | output/metadata tersimpan |
| AR-06 | SEBAGIAN | SESUAI | baseline ada, target TBD |
| AR-07 | TERPENUHI | SESUAI | avg prob, min 2 valid, inconsistent |

### 11. Temuan Prioritas

| Prioritas | ID | Temuan | Bukti | Dampak/Rekomendasi |
|---|---|---|---|---|
| Tinggi | T1 | `requirements.txt` (huruf kecil) dan `REQUIREMENTS.txt` tidak ada di root; README masih merujuk `pip install -r requirements.txt`. | listing root; `README.md:78-86` | Setup ulang gampang gagal; pulihkan file dependensi kanonik. |
| Tinggi | T2 | Lock lingkungan tidak sinkron dengan aktual (Python 3.14.4, Django 6.1.4; dokumen 7.3A sebut Django 5.x dan tidak sebut PyWavelets). | `pip freeze`, `REQUIREMENTS.txt:148-160` | Risiko drift; pin dan dokumentasikan env yang benar. |
| Sedang | T3 | Artefak model `.pth` besar di workspace; `.gitignore` tidak mengecualikan `models/*.pth`/artefak besar. | `.gitignore`, ukuran `models/` | Risiko repo bloat; tetapkan kebijakan LFS/artefak. |
| Sedang | T4 | Upload gambar disimpan permanen tanpa retensi/pembersihan otomatis. | `models.py:48,83`, `views.py:389-396` | Pertumbuhan storage/privasi; tambah kebijakan retensi. |
| Sedang | T5 | `load_calibration()` fallback default diam-diam saat file kalibrasi hilang/rusak. | `ml/ood.py:24-47` | Perilaku OOD bisa berubah tanpa alarm; pertimbangkan warning/fail-fast. |
| Sedang | T6 | Validasi content-type mengizinkan header kosong; keamanan bergantung PIL verify/re-encode. | `services.py:78-82` | Perketat validasi magic bytes/tipe eksplisit. |
| Sedang | T7 | Tidak ada throttling endpoint identifikasi (3 inferensi/request). | `views.py:167-257` | Risiko beban CPU/abuse; tambahkan rate limit. |
| Rendah | T8 | Inkonsistensi nama UI ("Blas (daun)" vs "Blas (Leaf Blast)", footer menyebut "Penyakit Blas Padi"). | `views.py:116`, `base.html:47-49` | Membingungkan pengguna/dokumen. |
| Rendah | T9 | Artefak deprecated masih ada (`src/predict.py`, notebook lama, artifacts lama). | `src/predict.py`, `artifacts/`, `notebooks/` | Kebingungan maintenance; arsipkan/beri batas jelas. |
| Rendah | T10 | Import `json` tidak terpakai di `core/tests.py`. | `core/tests.py:2` | Kecil; rapikan saat refactor. |
| Rendah | T11 | Fallback SECRET_KEY dev-only hardcoded di settings (aman hanya DEBUG/test). | `settings.py:50-52` | Pastikan tidak pernah aktif di produksi. |
| Rendah | T12 | File sementara Office `~$...docx` ada di `DATA KEBUTUHAN/`. | listing `DATA KEBUTUHAN/` | Sampah workspace; bersihkan. |
| Info | T13 | Tidak terlihat CI workflow di repo. | struktur root | TIDAK DAPAT DIPASTIKAN status CI eksternal. |

## C. Tabel Temuan Berprioritas

| Prioritas | ID | Ringkas | Status |
|---|---|---|---|
| Tinggi | T1 | File requirements tidak ada di root, README tetap merujuknya | Terbuka |
| Tinggi | T2 | Versi Python/Django/deps drift dari dokumen lock | Terbuka |
| Sedang | T3 | Kebijakan artefak model besar/.gitignore belum selaras | Terbuka |
| Sedang | T4 | Tidak ada retensi file upload prediksi | Terbuka |
| Sedang | T5 | OOD calibration fallback silent | Terbuka |
| Sedang | T6 | Validasi content-type longgar saat kosong | Terbuka |
| Sedang | T7 | Tidak ada rate limiting inferensi | Terbuka |
| Rendah | T8 | Inkonsistensi penamaan label/footer | Terbuka |
| Rendah | T9 | Artefak deprecated masih bercampur | Terbuka |
| Rendah | T10 | Import tidak terpakai di test | Terbuka |
| Rendah | T11 | Fallback SECRET_KEY dev-only ada di kode | Terkendali |
| Rendah | T12 | File sementara Office tertinggal | Terbuka |
| Info | T13 | CI workflow tidak terlihat | Tidak dapat dipastikan |

## D. Konteks Ringkas untuk Asisten AI

SIPADI adalah aplikasi Django (SQLite, template Bootstrap) untuk identifikasi awal penyakit daun padi dari foto. Kode utama ada di `config/` dan `core/`; pipeline ML ada di `ml/`; artefak model aktif ada di `models/`.

Alur utama: pengguna buka `/identifikasi/`, unggah 3 foto wajib (`foto_1` area gejala, `foto_2` daun keseluruhan, `foto_3` batang area gejala). `core.forms.IdentifikasiForm` memvalidasi field wajib; `core.services.validate_and_clean_upload()` memvalidasi ukuran (default 5 MB/foto), content type, pixel limit (20 MP), format JPG/PNG/WEBP, membaca ulang dengan Pillow, dan menyimpan ulang gambar (EXIF dibuang). `core.views._identifikasi_multifoto()` menolak foto duplikat lewat SHA-256, menyimpan `Prediksi` + 3 `PrediksiFoto`, lalu memanggil `core.ml_loader.predict_image()` per foto.

Inference: `core.ml_loader` memuat singleton `ml.predict.Predictor` (thread lock, torch threads=2). `Predictor` memuat MobileNetV3-Small (`ml.model.build_model`) dari `models/best_model.pth`, resize 224 + normalisasi ImageNet, menghasilkan softmax 7 kelas. Mapping index->label_id: 0->0,1->1,2->2,3->3,4->4,5->5,6->7. Label 6 (gambar tidak sesuai/gejala tidak dikenali) **bukan kelas model**.

OOD/gate: `ml.ood` menghitung `energy`, `entropy`, `max_prob`, `margin` dari logits dan kualitas gambar (`sharpness` Laplacian, `brightness`, `green_fraction`). Kalibrasi dibaca dari `models/ood_calibration.json` (val, n=77, model best_model.pth). Jika OOD/kualitas buruk atau confidence rendah, status foto jadi `tidak_yakin` dan foto bisa ditandai tidak dipakai.

Gabungan multifoto: `ml/multifoto.combine_photo_results()` merata-ratakan probabilitas foto valid dengan bobot sama. Butuh minimal 2 foto valid; jika kurang -> `needs_retake`. Jika top-1 antar foto valid berbeda dan masing-masing > LOW (0.50) -> `inconsistent`, status `tidak_yakin`. Status akhir: HIGH>=0.75 normal, LOW>=0.50 kemungkinan, selain itu tidak yakin. Hasil disimpan ke `Prediksi` (`top_k`, `status`, `confidence`, `ood_reasons`, `analysis_meta`, `quality_metrics`) dan ditampilkan di halaman hasil/riwayat.

Data/evaluasi: dataset 500 gambar (train 350, val 77, test 73), 7 label seimbang. Model aktif seed43: test accuracy 0.7671, macro-F1 0.7556; paling lemah NBS (recall 0.40). Test Django saat audit: 23 OK (`DJANGO_DEBUG=True`). 

Keterbatasan utama: akurasi bukan klaim produksi; domain shift (dataset publik Bangladesh vs lokal) berisiko; label 6 belum dilatih; konten penyakit masih draft/perlu verifikasi pakar; file requirements root hilang/tidak sinkron; static/media produksi dan throttling belum matang.
