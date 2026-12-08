# TODO - SIPADI

Checklist pengembangan SIPADI (scope revisi: identifikasi awal penyakit daun padi, 8 label). Perbarui status saat pekerjaan berjalan.

**Legenda status:** `[ ]` belum, `[~]` proses/sebagian, `[x]` selesai.  
**Catatan penting (keputusan 2026-12-02):** Model memiliki **7 kelas terlatih** (label 0,1,2,3,4,5,7). **Label 6 "Gambar tidak sesuai / gejala tidak dikenali" adalah STATUS HASIL dari gerbang OOD + ambang keyakinan, bukan kelas terlatih.** Lihat `docs/KEPUTUSAN_DAN_TERBUKA.md`.

## Fase 1 - Analisis Kebutuhan dan Dataset
- [x] Baca dan inventarisasi dokumen kebutuhan, README, TODO, struktur proyek, dan dataset. (selesai)
- [x] Revisi dokumen kebutuhan: `REQUIREMENTS.txt`, `TODO.md`, `README.md`, `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md`. (selesai; disinkronkan lagi 2026-12-02)
- [x] Buat cadangan dokumen lama di `docs/backup_20261201/`. (selesai)
- [x] Audit status proyek read-only dan laporan `docs/AUDIT_STATUS_20261202.md`. (selesai, 2026-12-02)
- [ ] Konfirmasi ruang lingkup MVP dan 8 label dengan stakeholder (petani/admin/penyuluh). **Ketergantungan:** stakeholder.
- [~] Konfirmasi definisi kelas 6 dan kebijakan "hasil tidak pasti". **Ketergantungan:** stakeholder. (keputusan teknis sementara: label 6 = status hasil OOD/ambang, bukan kelas terlatih; perlu konfirmasi stakeholder)
- [ ] Verifikasi lisensi/syarat penggunaan dataset publik: RiceLeafBD Dhaka/Savar (doi 10.17632/sjkptpgv79.1), RiceLeafBD Sylhet/Dhaka (doi 10.17632/kx9rx8p2mz.1), UCI Rice Leaf Diseases (id 486), Mendeley g7tcwvshff.1. **Ketergantungan:** akses sumber; status saat ini **TBD**.
- [ ] Verifikasi pemetaan folder `data-gambar/Rice` (1328 file) ke kelas target; putuskan pakai/tidak. **Ketergantungan:** inspeksi visual/metadata sumber.
- [ ] Tentukan sumber data label 6 jika ingin dilatih sebagai kelas model (opsional, masa depan). **Ketergantungan:** keputusan produk/sumber data.
- [ ] Definisikan target kuantitatif evaluasi awal (akurasi/F1 per kelas) setelah baseline. **Ketergantungan:** keputusan stakeholder; baseline 7 kelas ada (test acc 0.7671, macro-F1 0.7556).

## Fase 2 - Persiapan Data
- [x] Buat skrip persiapan dataset: `scripts/prepare_dataset.py` + `scripts/dataset_mapping.json` (dry-run, seed 42, total-samples 500, validasi, dedup MD5/phash, manifest, laporan). (selesai)
- [x] Inventarisasi data existing `data-gambar/` dan jalankan dry-run; laporan `reports/dataset_report.md/.csv`, manifest `dataset/manifest.csv`. (selesai)
- [x] Instal `imagehash` di venv `padi` dan aktifkan dedup perceptual (phash) di `prepare_dataset.py`. (selesai)
- [x] Jalankan copy final ke `dataset/train|val|test/<label>/` (7 label terisi; label 6 kosong). `reports/materialisasi_dataset.md`: PASS, leakage 0. (selesai, 2026-12-01)
- [~] Lengkapi data label 6 (jika diputuskan dilatih). Label 0-5,7 sudah terisi; **label 6 = 0 gambar** (ditangani OOD sementara). **Ketergantungan:** keputusan/sumber data.
- [~] Verifikasi/pemetaan visual `data-gambar/Rice` (1328 file, 585 original + 743 augmented) — masih TBD/EXCLUDE. **Ketergantungan:** inspeksi visual.
- [ ] Verifikasi lisensi semua sumber dataset publik dan catat status di mapping/REQUIREMENTS. **Ketergantungan:** cek manual lisensi; semua TBD.
- [x] Pemeriksaan kebocoran split/duplikat: `reports/split_leakage.csv` kosong; materialisasi PASS (path/MD5/near-dup leakage 0). (selesai)
- [~] Pemeriksaan near-duplicate/kualitas lanjutan: `reports/near_duplicates.csv` (921 baris), `reports/cross_label_duplicates.csv` (164, md5 162 + phash 2), dan audit Savar `reports/audit_savar.md`. **81 grup MD5 lintas folder/label** dan **4 pasangan NBS vs Normal (d<=4)** perlu tinjauan manual; T=6 menemukan 1 grup Sheath terindikasi bocor lintas split. 4 pasangan kuat tersebut tidak termasuk 227 gambar terpilih. (sebagian)
- [ ] Analisis ketidakseimbangan kelas dan rencana penanganan (augmentasi saat training/weighting/sampling). **Ketergantungan:** keputusan scope data.
- [ ] Dokumentasikan risiko domain shift (Bangladesh vs Indonesia) dan mitigasi. **Ketergantungan:** evaluasi/data lokal.
- [~] Verifikasi jumlah file Savar (3150 vs 2545; selisih 605). Audit 2026-12-02: 3150 valid JPEG 300x300 tanpa EXIF, 3147 MD5 unik, estimasi unik T=6 2293; selisih tidak searah, bukan augmentasi sederhana. **Penyebab pasti TIDAK DAPAT DIPASTIKAN** tanpa manifest/hash resmi; PDF tidak terbaca. Lihat `reports/audit_savar.md`.

## Fase 3 - Pelatihan dan Evaluasi Model
- [x] Pipeline pelatihan PyTorch klasifikasi gambar 7 kelas terlatih (`ml/train.py`, `ml/dataset.py`, `ml/model.py`, `ml/config.py`). (selesai; label 6 ditunda)
- [~] Transfer learning ImageNet: **MobileNetV3-Small** diimplementasikan; EfficientNet-B0/ResNet-50 belum dibandingkan sebagai baseline baru. (sebagian)
- [x] Latih baseline dan catat konfigurasi (seed 42/43/44, log CSV, model card). (selesai)
- [x] Evaluasi: akurasi, precision/recall/F1 per kelas, confusion matrix, misclassified. Model seed43: test acc 0.7671, macro-F1 0.7556. (selesai; 7 kelas)
- [~] Tentukan ambang kepercayaan operasional. Implementasi saat ini: **HIGH 0,75 / LOW 0,50**, configurable via env; OOD gate terkalibrasi val. Perlu evaluasi/konfirmasi stakeholder. (sebagian)
- [x] Pilih model terbaik dan ekspor artefak (`models/best_model.pth`, `models/class_names.json`, `models/ood_calibration.json`, `reports/evaluasi_model.md`). (selesai)
- [x] Dokumentasikan hasil, batasan, dan risiko domain shift (`reports/evaluasi_model.md`, `docs/pelatihan_model.md`). (selesai; jangan klaim akurasi produksi)
- [ ] Latih model 8 kelas jika label 6 diputuskan memiliki data latih yang cukup. **Ketergantungan:** Fase 2 data label 6.

## Fase 4 - Perubahan Aplikasi Django dan Database
- [x] Perbarui skema/model data: `Penyakit`, `Prediksi` (confidence, label, status, raw probs, `ood_reasons`, `quality_metrics`, `jumlah_foto`, `analysis_meta`), `PrediksiFoto`, `UmpanBalik`. (selesai; migrasi 0001-0004)
- [~] Migrasi/strategi kompatibilitas riwayat lama K1-K4/bukan_blas. Keputusan: arsip read-only; belum ada data lama di DB aktif yang dimigrasikan otomatis. (sebagian/keputusan dicatat)
- [x] Service inferensi Django 7 kelas + OOD: `core/ml_loader.py`, `core/services.py`, `ml/predict.py`, `ml/ood.py`. Top-3, threshold configurable, status tidak_yakin/kelas 6 via OOD. (selesai)
- [x] Implementasi alur **3 foto wajib**: form `foto_1..foto_3`, preview, validasi format/ukuran/duplikat SHA-256, fallback legacy `image`. (selesai 2026-12-04)
- [x] Simpan hasil per foto di `PrediksiFoto` dan hasil gabungan di `Prediksi`; `Prediksi.gambar` tetap foto pertama untuk kompatibilitas. (selesai 2026-12-04)
- [x] Logika gabungan `ml/multifoto.py`: rata-rata probabilitas berbobot sama, minimal 2 foto valid, penanda `needs_retake` dan `inconsistent`, threshold HIGH/LOW. (selesai 2026-12-04)
- [x] UI: unggah daun, hasil per foto + gabungan (label, confidence, top-3), pesan hasil tidak pasti/perlu foto ulang/tidak konsisten, disclaimer, riwayat 3 foto/1 foto, feedback. (selesai 2026-12-04)
- [~] Konten informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan hubungi penyuluh); CRUD admin ada, tetapi konten perlu verifikasi pakar. (sebagian)
- [x] Validasi upload, logging, dan penanganan error ramah pengguna. (selesai; JPEG/PNG/WEBP, maks 5 MB, 20 MP)
- [~] Tinjau keamanan: validasi MIME/ukuran, CSRF, secret/env, akses admin. `DEBUG` default kini False; `DJANGO_SECRET_KEY` wajib saat DEBUG=False; ada `.env.example`. (sebagian; cookie secure/HSTS/HTTPS deployment belum diuji)
- [x] Akses lewat Cloudflare Quick Tunnel sudah berjalan (konfirmasi pengguna). `ALLOWED_HOSTS` dan `CSRF_TRUSTED_ORIGINS` mencakup `*.trycloudflare.com`. (selesai)

## Fase 5 - Pengujian dan Dokumentasi
- [x] Uji unit/integrasi: **23 test Django, OK** (2026-12-04; 0 gagal/error), termasuk 13 test lama + 10 test multifoto (`MultifotoLogicTests`, `MultifotoViewTests`), serta `tests/test_ood.py`, `tests/test_mapping.py`. (selesai)
- [ ] Uji data/model: evaluasi pada test set terpisah sudah ada (7 kelas); uji gambar buram/non-daun/gejala luar daftar pada alur Django perlu diperluas. **Ketergantungan:** Fase 4.
- [ ] Uji performa inferensi; target TBD setelah baseline lingkungan. **Ketergantungan:** Fase 4.
- [ ] Uji kompatibilitas browser modern/mobile-desktop. **Ketergantungan:** UI.
- [ ] Review konten medis/pertanian oleh penyuluh/ahli; pastikan tidak ada dosis/pestisida spesifik. **Ketergantungan:** konten penyakit.
- [ ] UAT dengan sampel pengguna petani; perbaiki feedback. **Ketergantungan:** fitur MVP stabil.
- [~] Perbarui README/dokumen teknis/cara run-test-deploy sesuai implementasi aktual. (sebagian; sinkronisasi multifoto 2026-12-04; deploy HTTPS/static/media belum diuji)
- [ ] Verifikasi semua FR/NFR/DR yang disepakati untuk MVP. **Ketergantungan:** pengujian selesai.

## Item Multifoto (2026-12-04)
- [x] Backup file terdampak ke `docs/backup_2026-12-04_multifoto/` sebelum perubahan. (selesai)
- [x] Migrasi aditif `core.0004_prediksi_analysis_meta_prediksi_jumlah_foto_and_more.py`; data lama tetap valid dengan `jumlah_foto=1`. (selesai)
- [x] Uji manual 3 foto dari `dataset_v2/test` (label 0, 1, 7) melalui test client: prediksi tersimpan, 3 `PrediksiFoto`, halaman hasil/riwayat HTTP 200, lalu data uji dibersihkan. (selesai)
- [x] Dokumentasi alur multifoto di `README.md`, `REQUIREMENTS.txt`, `docs/KEPUTUSAN_DAN_TERBUKA.md`, dan `reports/LAPORAN_MULTIFOTO_2026-12-04.md`. (selesai)
- [ ] Evaluasi kuantitatif multifoto dengan dataset multi-foto berlabel; saat ini belum ada klaim peningkatan akurasi. **Ketergantungan:** data evaluasi baru.
- [ ] Putuskan apakah bobot kualitas akan dipakai dan apakah pengguna boleh mengunggah hanya 2 foto. **Ketergantungan:** keputusan produk.

## Item Baru (dari audit 2026-12-02)
- [ ] Inisialisasi Git (`git init`), buat `.gitignore` yang tepat (venv, db, media, cache, model besar sesuai kebijakan), dan commit baseline. **Ketergantungan:** keputusan kebijakan artefak besar/LFS.
- [x] Hardening settings dasar: `DEBUG` default False, `DJANGO_SECRET_KEY` wajib via env saat DEBUG=False (error jelas jika kosong), `.env.example` dibuat, cookie secure/nosniff aktif saat DEBUG=False. (selesai 2026-12-02; deploy HTTPS/proxy belum diuji)
- [x] Jalankan ulang test Django/pytest pasca perubahan OOD: **13 test, OK** (2026-12-02). **Ketergantungan:** environment aktif.
- [ ] Verifikasi produksi: `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS` domain nyata, HTTPS/proxy, dan penyajian `media/`/static via web server/object storage. `runserver` tidak menyajikan static/media saat DEBUG=False; `--insecure` hanya untuk demo. Cookie Secure membuat login admin via HTTP gagal. **Ketergantungan:** target deployment.
- [~] Rekonsiliasi Savar 3150 vs 2545 dengan manifest/hash resmi tingkat file. Audit selesai (`reports/audit_savar.md`); penyebab pasti TIDAK DAPAT DIPASTIKAN dari data lokal. **Ketergantungan:** akses sumber.
- [ ] Tinjau manual 81 grup duplikat MD5 lintas folder/label sumber (`reports/cross_label_duplicates.csv`). **Ketergantungan:** waktu review.
- [x] Tindak lanjut audit Savar: tambahkan **transform-aware + burst grouping** ke dedup/group-split tanpa mengubah data mentah; materialisasi `dataset_v2/` (500 gambar, leakage 0). (selesai 2026-12-02; retraining v2 selesai 2026-12-03)
- [~] Review manual 4 pasangan **NBS vs Normal** (pHash d<=4) untuk memutuskan label; galeri siap di `reports/v2/review_konflik.html`, tetapi keputusan label belum diambil. **Ketergantungan:** review pakar.
- [x] Perbaiki grup Sheath/burst yang sebelumnya bocor lintas split lewat group-split transform-aware + burst; `dataset_v2` leakage transform/burst = 0. Verifikasi visual galeri masih disarankan. (selesai 2026-12-02)
- [x] Retraining/evaluasi ulang pada `dataset_v2` sesuai instruksi pengguna 2026-12-03: 3 seed, artefak di `models/v2/`, laporan di `reports/v2/training/`. Integrity check PASS; model dipilih dari val (seed43); OOD dikalibrasi ulang. (selesai)
- [ ] **Keputusan pengguna:** aktifkan atau tidak model v2 di Django. Saat ini **BELUM aktif**; aplikasi masih memakai `models/best_model.pth` lama. Jangan mengaktifkan tanpa keputusan eksplisit. **Ketergantungan:** keputusan pengguna + review pakar.
- [ ] Tambah/label ulang data untuk kelas lemah v2: Tungro (recall test ~0.61), Blas vs NBS (saling tertukar), dan Blas pada val (F1 ~0.47). **Ketergantungan:** review pakar + sumber data baru.
- [~] Review manual 4 pasangan **NBS vs Normal** dan grup Sheath di galeri `reports/v2/review_konflik.html` masih terbuka; tidak mengubah hasil retraining yang sudah dijalankan. **Ketergantungan:** review pakar.
- [ ] Verifikasi lisensi semua sumber dataset (g7tcwvshff.1, sjkptpgv79.1, kx9rx8p2mz.1, UCI 486) sebelum publikasi/deployment. **Ketergantungan:** akses sumber.
- [ ] UAT dengan petani/penyuluh dan review konten pertanian oleh pakar. **Ketergantungan:** MVP stabil.
- [ ] Bersihkan/tandai artefak lama: `artifacts/` EfficientNet K1-K4, `notebooks/sipadi_blas_training.ipynb`, `src/predict.py` (DEPRECATED di dokumen; keputusan hapus/arsip terpisah). **Ketergantungan:** konfirmasi tidak dipakai.

## Item Terdampak dari Scope Lama (status historis)
- [x] Inisialisasi proyek Django dan struktur aplikasi (`config`, `core`). (selesai, masih berlaku)
- [x] Konfigurasi SQLite dev dan env dasar. (selesai, masih berlaku)
- [x] Struktur label dataset awal lama dan notebook training blas. (selesai scope lama; **DEPRECATED**, perlu revisi bila dipakai lagi)
- [x] Upload gambar, inferensi, hasil, flag uncertain, fallback marking. (selesai; sekarang 7 kelas terlatih + OOD label 6 sebagai status hasil)
- [x] Halaman beranda/unggah/hasil responsif dasar. (selesai; terus diperbarui)
