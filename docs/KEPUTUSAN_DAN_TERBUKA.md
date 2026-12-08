# Keputusan Final dan Pertanyaan Terbuka - SIPADI

- **Tanggal:** 2026-12-02 (audit Savar); pembaruan 2026-12-03 (retraining dan evaluasi v2); pembaruan 2026-12-04 (alur multifoto)
- **Dasar:** `docs/AUDIT_STATUS_20261202.md`, `reports/audit_savar.md`, hasil sinkronisasi dokumen, `reports/LAPORAN_MULTIFOTO_2026-12-04.md`.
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

### D6. Hasil audit dataset Savar (2026-12-02)
- Laporan lengkap: `reports/audit_savar.md`.
- **3150** file lokal semuanya **JPEG/RGB 300x300**, tanpa EXIF, ukuran 0,003-0,015 MB. Salinan lokal adalah versi terproses/resize, bukan file kamera mentah (pelaku resize **TIDAK DAPAT DIPASTIKAN**).
- Selisih **605** terhadap angka resmi **tidak searah**: Blast +381, NBS +147, Sheath +172, Tungro -6, Normal -89. **Bukan augmentasi sederhana.**
- Dedup near-duplicate **tidak menyelesaikan selisih**. Estimasi unik T=6: Blast 474, NBS 358, Normal 586, Sheath 507, Tungro 368 (total 2293); dibanding resmi 339/329/923/454/500.
- Mayoritas near-duplicate adalah **burst** foto berurutan; pasangan non-identitas (rotasi/flip) pada d<=4 hanya **2**, pada d<=6 ada **19**. Tidak ada bukti augmentasi masif.
- Konflik lintas kelas kuat hanya **4 pasangan NBS vs Normal** (d<=4, nama berjeda 1-3 detik). T=10 over-merge dan tidak dipakai untuk klaim.
- Dampak ke 227 gambar Savar terpilih: T=6 **92** di grup within-class; **4 flag lintas kelas lemah (d=6, sebagian transform-only)** dan **tidak ada** yang termasuk 4 pasangan kuat NBS vs Normal; **1 grup terindikasi bocor lintas split** (5 Sheath train/val, terhubung via rot90).
- Rekomendasi: gunakan **T=6** sebagai ambang konservatif; tambahkan **transform-aware + burst grouping** pada dedup/group-split; tinjau manual 4 pasangan NBS-Normal; jangan klaim augmentasi sebagai penyebab selisih.
- **Status penyebab pasti selisih: TIDAK DAPAT DIPASTIKAN** tanpa manifest/hash resmi tingkat file.

### D7. Dedup transform-aware + burst grouping dan dataset_v2 (2026-12-02)
- Backup sebelum perubahan: `docs/backup_20261203_dedup/` (script, mapping, reports). Dataset lama `dataset/` **tidak ditimpa**.
- Konfigurasi final: `--near-dup-threshold 6`, `--cross-transform-threshold 4`, `--burst-gap-seconds 10`, `--burst-max-span-seconds 120`, `--group-split`, seed 42.
- pHash memakai praproses audit (grayscale resize 256x256) dan **8 dihedral transform** (identity, flip H/V, rot90/180/270, transpose, transverse).
- Burst grouping memakai timestamp dari nama file: sesi baru jika beda tanggal, jeda >10 detik, atau span sesi >120 detik. Kriteria ini berasal dari audit pasangan exact-phash Savar dan diparameterkan.
- Konflik lintas label memakai MD5 atau transform-aware pHash <=4; semua anggota konflik dihapus dari semua label. Empat pasangan audit NBS-Normal tercakup; total 26 pasangan konflik transform terdeteksi (40 gambar ditolak).
- Hasil materialisasi `dataset_v2/`: **500 gambar**, label 0=71, 1=72, 2=71, 3=72, 4=72, 5=71, 7=71; split train 50/label, val 11/label, test 10-11/label.
- Verifikasi: path/MD5/near-dup/transform/burst lintas split = **0**; integrity check **PASS** (`reports/v2/integrity_check.md`). Dataset lama punya 37 pasangan burst/near-dup lintas split; metode baru menurunkannya ke 0.
- Laporan baru: `reports/v2/dataset_report.md`, `compare_before_after.md`, `groups.csv`, `cross_label_transform_pairs.csv`, dan galeri `reports/v2/review_konflik.html` (4 pasangan audit + konflik lain + grup Sheath).
- **Status retraining (2026-12-03):** sesuai instruksi pengguna, dataset_v2 sudah dipakai untuk retraining/evaluasi ulang (lihat D8). Review manual 4 pasangan NBS-Normal dan grup Sheath tetap terbuka untuk perbaikan data berikutnya.

### D8. Retraining dan evaluasi ulang v2 (2026-12-03)
- Dilakukan sesuai instruksi pengguna, **tanpa mengubah aplikasi Django**. `ml/config.py` tidak diubah; path v2 di-override saat runtime oleh `scripts/retrain_v2.py`, `scripts/evaluate_v2.py`, dan `scripts/calibrate_v2.py`.
- Konfigurasi identik dengan training sebelumnya: MobileNetV3-Small pretrained, 7 kelas (0,1,2,3,4,5,7), seed 42/43/44, epoch 10+20 dengan early stopping patience 7, batch 16, lr head 1e-3/lr backbone 1e-4, label smoothing 0.1. Detail lengkap: `reports/v2/training/konfigurasi.md`.
- Integrity check PASS; 500 gambar (train 350, val 77, test 73).
- Hasil test 3 seed: accuracy 0.8219/0.8082/0.7534 (mean 0.7945 ± 0.0362); macro-F1 0.8127/0.8102/0.7625 (mean 0.7951 ± 0.0283). Hasil val: mean accuracy 0.6970 ± 0.0270, macro-F1 0.6951 ± 0.0198.
- **Model v2 terbaik dipilih dari VALIDASI:** seed 43 (val macro-F1 0.7147). Test tidak dipakai untuk seleksi.
- Artefak baru: `models/v2/seed{42,43,44}_best.pth`, `models/v2/best_model.pth` (salinan seed43), `models/v2/class_names.json`, `models/v2/ood_calibration.json` (kalibrasi val, 77 gambar). Laporan: `reports/v2/training/`.
- **Keputusan aktivasi: BELUM.** Aplikasi masih memakai `models/best_model.pth`, `models/class_names.json`, dan `models/ood_calibration.json` lama. Jangan mengarahkan Django ke `models/v2/` tanpa keputusan eksplisit.
- Perbandingan dengan hasil lama memuat caveat wajib: hasil lama dihitung pada dataset dengan **37 grup bocor lintas split** dan test set kedua dataset **tidak identik**, sehingga angkanya tidak sepenuhnya sebanding. Lihat `reports/v2/training/perbandingan.md`.

### D9. Alur identifikasi 3 foto (2026-12-04)
- Identifikasi memakai **3 foto wajib** dari tanaman yang sama: `foto_1` area gejala dekat, `foto_2` seluruh daun/pelepah, `foto_3` daun/pelepah lain atau sisi sebaliknya.
- Form baru memakai `IdentifikasiForm`; fallback legacy field `image` dipertahankan agar 13 test lama dan pemanggil lama tetap berfungsi.
- Setiap foto divalidasi format/MIME/ukuran/piksel, di-hash SHA-256, dan ditolak bila identik dengan slot lain.
- Setiap foto diinferensi dengan model aktif yang sama; hasil per foto disimpan di `PrediksiFoto` (termasuk probabilitas penuh, top-k, status, OOD reasons, quality metrics, model version, inference ms).
- Hasil gabungan disimpan di `Prediksi` dengan `jumlah_foto=3` dan `analysis_meta`. `Prediksi.gambar` diisi foto pertama untuk kompatibilitas riwayat/kode lama.
- Gabungan memakai **rata-rata probabilitas softmax berbobot sama** (belum ada pembobotan kualitas). Hal ini dipilih karena belum ada data validasi untuk bobot kualitas.
- Kurang dari **2 foto valid** -> `status=tidak_yakin`, `analysis_meta.needs_retake=True`, label penyakit tidak ditampilkan.
- Label teratas antar foto valid berbeda dan masing-masing **> LOW 0,50** -> `analysis_meta.inconsistent=True`, status `tidak_yakin`, label gabungan tidak ditampilkan.
- Status DB tetap `normal/kemungkinan/tidak_yakin`; teks “Perlu foto ulang” dan “Hasil tidak konsisten” diturunkan dari `analysis_meta`.
- Migrasi `core.0004` bersifat aditif; data lama tetap valid dengan `jumlah_foto=1` default.
- **Tidak ada klaim peningkatan akurasi** dari multifoto; evaluasi kuantitatif belum dilakukan.
- Backup sebelum perubahan: `docs/backup_2026-12-04_multifoto/`. Laporan: `reports/LAPORAN_MULTIFOTO_2026-12-04.md`.

---

## 2. Dampak ke Dokumen Lain
- `README.md`: status, label, ambang, format upload, struktur folder, artefak deprecated, catatan demo static/media.
- `TODO.md`: checkbox Fase 2-4 disesuaikan bukti; L47 diperbaiki; item baru dari audit; tindak lanjut Savar.
- `REQUIREMENTS.txt`: status per FR/NFR/DR/AR diperbarui; AR-04 diganti; format upload dan label 6 disesuaikan; temuan Savar.
- `reports/audit_savar.md`: laporan audit Savar 2026-12-02 (baru).
- `reports/v2/`: laporan dedup transform-aware/burst, perbandingan sebelum-sesudah, grup, pair konflik, integrity, dan galeri `review_konflik.html`.
- `reports/v2/training/`: konfigurasi, metrik per seed, confusion matrix, daftar salah klasifikasi, ringkasan, analisis kesalahan, perbandingan, dan `selection.json`.
- `models/v2/`: checkpoint 3 seed, `best_model.pth`, `class_names.json`, `ood_calibration.json` (**tidak aktif** di aplikasi).
- `dataset_v2/`: dataset hasil dedup v2 (500 gambar, 7 label aktif; sudah dipakai retraining/evaluasi v2).
- `core/models.py`, `core/migrations/0004_*`, `ml/multifoto.py`, `core/forms.py`, `core/views.py`, template hasil/riwayat/identifikasi: implementasi multifoto.
- `reports/LAPORAN_MULTIFOTO_2026-12-04.md`: laporan implementasi, pengujian, dan batasan multifoto.
- `docs/AUDIT_STATUS_20261202.md`: tetap sebagai bukti audit (tidak diubah isinya, hanya rujukan).

---

## 3. Pertanyaan Terbuka yang Tersisa

### P1. Data label 6 jika ingin dilatih
- Saat ini label 6 **tidak punya data latih** (`dataset/*/6` = 0).
- Perlu keputusan produk: tetap sebagai status OOD, atau dilatih sebagai kelas model.
- Jika dilatih: sumber data (non-padi, buram, gejala luar daftar; kandidat subset UCI leaf smut) dan volume per kategori harus ditetapkan.
- **Status: TBD.**

### P2. Savar 3150 vs 2545
- `data-gambar/RiceLeafBD_Savar` berisi **3150** file; halaman dataset menyebut **2545**; selisih **605**.
- Audit 2026-12-02 (`reports/audit_savar.md`): 3150 file valid **JPEG/RGB 300x300 tanpa EXIF**; **3147 MD5 unik** (3 file ekstra duplikat); estimasi unik T=6 = **2293**.
- Selisih **tidak searah** (Blast +381, NBS +147, Sheath +172, Tungro -6, Normal -89) dan tetap tidak konsisten setelah dedup. Ini menunjukkan **perbedaan versi/komposisi/split**, bukan augmentasi sederhana.
- Pasangan transformasi non-identitas d<=4 hanya **2**; augmentasi bukan penyebab utama.
- PDF deskripsi/lisensi tidak dapat dibaca saat audit (tidak ada pustaka PDF; instalasi dilarang).
- **Status: sebagian terjelaskan oleh duplikat/burst; penyebab pasti TIDAK DAPAT DIPASTIKAN tanpa manifest/hash resmi tingkat file.**

### P3. Duplikat lintas label
- Ditemukan **81 grup MD5 identik** di lebih dari satu folder/label sumber (**162 file**).
- Contoh: `Healthy _leaf` vs `Tungro`; `Brown Spot` vs `RiceLeafBD_Sylhet/Bacterial Leaf Blight`; `Tungro Virus` vs `RiceLeafBD_Sylhet`.
- Skrip sudah menolak cross-label duplicate (162 file ditolak), tetapi akar masalah pelabelan sumber perlu ditinjau manual.
- Khusus Savar: konflik lintas kelas kuat **4 pasangan NBS vs Normal** (pHash d<=4, nama berjeda 1-3 detik), tetapi **tidak ada** yang termasuk 227 gambar terpilih; T=6 menghasilkan 18 grup/57 gambar tetapi sebagian besar kemungkinan false positive; T=10 (111 grup/493 gambar) over-merge.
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
- **Perilaku statis/media saat `DEBUG=False`:**
  - `runserver` **tidak** menyajikan static secara otomatis saat `DEBUG=False` (kecuali `--insecure`), dan `config/urls.py` tidak mendaftarkan route media.
  - Opsi demo tunnel: (a) `runserver --insecure` hanya untuk demo (menyajikan static walau DEBUG=False; bukan untuk produksi), (b) `DJANGO_DEBUG=True` untuk demo lokal, (c) produksi: Nginx/Apache/object storage; WhiteNoise belum dipasang.
  - `SESSION_COOKIE_SECURE`/`CSRF_COOKIE_SECURE` aktif saat `DEBUG=False`, sehingga login admin lewat **http://127.0.0.1** akan gagal (cookie Secure tidak dikirim via HTTP). Gunakan HTTPS/tunnel, atau `DJANGO_DEBUG=True` untuk demo lokal.
- **Status: sebagian (dasar selesai; deployment/static/media belum diuji).**

### P9. Pengujian pasca-OOD
- **Selesai:** `python manage.py test` 2026-12-02 → **13 test, OK** (0 gagal, 0 error), termasuk `tests/test_ood.py` dan `core/tests.py`.
- **Status: selesai.**

### P10. UAT dan review pakar
- Review konten pertanian oleh penyuluh/ahli dan UAT dengan petani belum dilakukan.
- **Status: belum.**

### P11. Keputusan multifoto yang masih terbuka
- Apakah hasil gabungan akan memakai bobot kualitas (mis. confidence/OOD per foto) atau tetap rata-rata sama? Saat ini rata-rata sama.
- Apakah pengguna boleh mengunggah hanya 2 foto? Saat ini form mewajibkan 3 foto; hasil tetap dapat dihitung bila 2 dari 3 valid.
- Apakah teks/sudut pengambilan `foto_3` perlu diubah setelah UAT?
- **Status: TBD; butuh data evaluasi/UAT.**

---

## 4. Catatan Historis
- Perubahan OOD (label 6 sebagai status hasil) dikerjakan **sebelum** instruksi audit read-only dan **sudah ada di disk**; audit tidak mengubah/menghapusnya.
- Tanggal keputusan awal: **2026-12-02**; pembaruan audit Savar: **2026-12-02**.
