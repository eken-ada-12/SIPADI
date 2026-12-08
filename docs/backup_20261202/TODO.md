# TODO - SIPADI

Checklist pengembangan SIPADI (scope revisi: identifikasi awal penyakit daun padi, 8 kelas). Perbarui status saat pekerjaan berjalan.

**Legenda status:** `[ ]` belum, `[~]` proses, `[x]` selesai.  
**Catatan:** Item `[x]` dari scope blas lama ditandai "selesai (scope lama), perlu revisi scope baru" bila terdampak perubahan label/fitur.

## Fase 1 - Analisis Kebutuhan dan Dataset
- [x] Baca dan inventarisasi dokumen kebutuhan, README, TODO, struktur proyek, dan dataset. (selesai)
- [x] Revisi dokumen kebutuhan: `REQUIREMENTS.txt`, `TODO.md`, `README.md`, `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md`. (selesai)
- [x] Buat cadangan dokumen lama di `docs/backup_20261201/`. (selesai)
- [ ] Konfirmasi ruang lingkup MVP dan label 8 kelas dengan stakeholder (petani/admin/penyuluh). **Ketergantungan:** - 
- [ ] Konfirmasi definisi kelas 6 (bukan daun padi/buram/gejala luar daftar) dan kebijakan "hasil tidak pasti". **Ketergantungan:** stakeholder.
- [ ] Verifikasi lisensi/syarat penggunaan dataset publik: RiceLeafBD Dhaka/Savar (doi 10.17632/sjkptpgv79.1), RiceLeafBD Sylhet/Dhaka (doi 10.17632/kx9rx8p2mz.1), UCI Rice Leaf Diseases (id 486, subset leaf smut untuk kelas 6). **Ketergantungan:** akses sumber.
- [ ] Verifikasi pemetaan folder `data-gambar/Rice` (1328 file) ke kelas target (kandidat: Brown Spot/Sheath Blight/Narrow Brown Leaf Spot/TBD); putuskan pakai/tidak. **Ketergantungan:** inspeksi visual/metadata sumber.
- [ ] Tentukan sumber data kelas 2 (Bercak cokelat), kelas 3 (Hawar pelepah), kelas 5 (Bercak cokelat sempit), dan kelas 6 tambahan yang belum tercukupi. **Ketergantungan:** verifikasi dataset publik.
- [ ] Definisikan target kuantitatif evaluasi awal (akurasi/F1 per kelas) setelah baseline. **Ketergantungan:** hasil Fase 3 awal; sementara TBD.

## Fase 2 - Persiapan Data
- [x] Buat skrip persiapan dataset: `scripts/prepare_dataset.py` + `scripts/dataset_mapping.json` (dry-run, seed 42, total-samples 500, validasi, dedup MD5, manifest, laporan). **Ketergantungan:** Fase 1. (selesai; dry-run saja, belum salin data)
- [x] Inventarisasi data existing `data-gambar/` dan jalankan dry-run; laporan `reports/dataset_report.md/.csv`, manifest `dataset/manifest.csv`. **Ketergantungan:** mapping. (selesai)
- [ ] Lengkapi data label kosong (2,3,5,6) dan verifikasi visual `data-gambar/Rice` (TBD/EXCLUDE) sebelum copy final. **Ketergantungan:** verifikasi pengguna/sumber.
- [ ] Verifikasi lisensi semua sumber dataset publik dan catat status di mapping/REQUIREMENTS. **Ketergantungan:** cek manual lisensi.
- [ ] Jalankan copy final (`--dry-run` dihapus) hanya setelah dataset dinyatakan lengkap; hasilkan `dataset/train|val|test/<label>/`. **Ketergantungan:** data lengkap + persetujuan.
- [x] Instal `imagehash` di venv `padi` dan aktifkan dedup perceptual (phash) di `prepare_dataset.py`. **Ketergantungan:** environment. (selesai)
- [ ] Pemeriksaan kualitas lanjutan: near-duplicate antar sumber, review visual sampling, kebocoran augmentasi-asal. **Ketergantungan:** copy final/manifest.
- [ ] Analisis ketidakseimbangan kelas dan rencana penanganan (augmentasi saat training/weighting/sampling). **Ketergantungan:** data lengkap.
- [ ] Dokumentasikan risiko domain shift (Bangladesh vs Indonesia) dan mitigasi. **Ketergantungan:** Fase 1.

## Fase 3 - Pelatihan dan Evaluasi Model
- [ ] Perbarui pipeline pelatihan PyTorch untuk 8 kelas (bukan klasifikasi U-Net). **Ketergantungan:** Fase 2 manifest.
- [ ] Implementasi transfer learning ImageNet dengan kandidat backbone: MobileNetV3, EfficientNet-B0, ResNet-50. **Ketergantungan:** pipeline.
- [ ] Latih baseline, catat konfigurasi (seed, augmentasi, hyperparameter, versi lib). **Ketergantungan:** backbone siap.
- [ ] Evaluasi: akurasi, precision/recall/F1 per kelas, confusion matrix; analisis error kelas 6 dan ambang kepercayaan. **Ketergantungan:** model terlatih.
- [ ] Tentukan ambang kepercayaan operasional (awal 0,70, dapat diatur) berdasarkan hasil validasi. **Ketergantungan:** evaluasi.
- [ ] Pilih model terbaik lewat perbandingan uji; ekspor artefak (`.pt`, `labels.json`, model card). **Ketergantungan:** evaluasi kandidat.
- [ ] Dokumentasikan hasil, batasan, dan risiko domain shift; jangan klaim akurasi produksi tanpa bukti. **Ketergantungan:** evaluasi final.

## Fase 4 - Perubahan Aplikasi Django dan Database
- [ ] Perbarui skema/model data: label 8 kelas, hasil top-k, confidence, flag uncertain/kelas 6, metadata gambar, riwayat. **Ketergantungan:** Fase 1 keputusan data.
- [ ] Migrasi/strategi kompatibilitas data riwayat lama (K1-K4/bukan_blas) ke label baru atau arsip. **Ketergantungan:** skema baru.
- [ ] Perbarui service inferensi (`src/predict.py`) untuk 8 kelas, threshold 0,70 configurable, top-3, penanganan kelas 6. **Ketergantungan:** artefak model Fase 3.
- [ ] Perbarui UI: unggah daun, hasil (nama penyakit, confidence, top-3), pesan hasil tidak pasti/saran foto ulang, disclaimer. **Ketergantungan:** service inferensi.
- [ ] Perbarui konten informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan hubungi penyuluh); CRUD admin. **Ketergantungan:** model/konten.
- [ ] Perbarui validasi upload, logging, dan penanganan error ramah pengguna. **Ketergantungan:** UI/service.
- [ ] Tinjau keamanan: validasi MIME/ukuran, CSRF, secret/env, akses admin. **Ketergantungan:** perubahan backend.
- [ ] [x] Akses lewat Cloudflare Quick Tunnel sudah berjalan (konfirmasi pengguna). **Ketergantungan:** - 

## Fase 5 - Pengujian dan Dokumentasi
- [ ] Uji unit/integrasi: upload, validasi, inferensi, threshold/kelas 6, view utama, admin CRUD. **Ketergantungan:** Fase 4.
- [ ] Uji data/model: evaluasi pada test set terpisah; uji gambar buram/non-daun/gejala luar daftar. **Ketergantungan:** Fase 3-4.
- [ ] Uji performa inferensi; target TBD setelah baseline lingkungan. **Ketergantungan:** Fase 4.
- [ ] Uji kompatibilitas browser modern/mobile-desktop. **Ketergantungan:** UI.
- [ ] Review konten medis/pertanian oleh penyuluh/ahli; pastikan tidak ada dosis/pestisida spesifik. **Ketergantungan:** konten penyakit.
- [ ] UAT dengan sampel pengguna petani; perbaiki feedback. **Ketergantungan:** fitur MVP stabil.
- [ ] Perbarui README/dokumen teknis/cara run-test-deploy sesuai implementasi aktual. **Ketergantungan:** rilis MVP.
- [ ] Verifikasi semua FR/NFR/DR yang disepakati untuk MVP. **Ketergantungan:** pengujian selesai.

## Item Terdampak dari Scope Lama (status historis)
- [x] Inisialisasi proyek Django dan struktur aplikasi (`config`, `core`). (selesai, masih berlaku)
- [x] Konfigurasi SQLite dev dan env dasar. (selesai, masih berlaku)
- [x] Struktur label dataset awal lama dan notebook training blas. (selesai scope lama, perlu revisi scope baru)
- [x] Upload gambar, inferensi, hasil, flag uncertain, fallback marking. (selesai scope lama, perlu revisi ke 8 kelas)
- [x] Halaman beranda/unggah/hasil responsif dasar. (selesai scope lama, perlu revisi konten/label)