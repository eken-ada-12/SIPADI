# TODO - SIPADI

Checklist pengembangan berdasarkan analisis kebutuhan SIPADI. Perbarui status saat pekerjaan berjalan.

## Fase 0 - Perencanaan & Validasi
- [ ] Konfirmasi ruang lingkup MVP dengan stakeholder (petani/admin/penyuluh).
- [ ] Tetapkan format gambar, batas ukuran, dan aturan kualitas gambar.
- [ ] Validasi kategori/label gambar (K1-K4) bersama ahli/penyuluh pertanian.
- [ ] Definisikan struktur dataset dan proses anotasi/validasi data.
- [ ] Tentukan kebijakan disclaimer: hasil identifikasi awal, bukan diagnosis pasti.

## Fase 1 - Setup Proyek
- [x] Inisialisasi proyek Django dan struktur aplikasi (`config`, `core`).
- [ ] Konfigurasi environment Python, dependency management, dan `.gitignore`.
- [x] Konfigurasi database SQLite untuk tahap awal (MySQL ditunda).
- [x] Siapkan media/static dasar untuk pengembangan.
- [x] Siapkan konfigurasi env dasar untuk `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`.

## Fase 2 - Data & Model AI
- [x] Buat struktur label dataset awal (`data-gambar/labels.csv`) dan `group_id`.
- [x] Buat notebook training PyTorch (`notebooks/sipadi_blas_training.ipynb`).
- [ ] Validasi/bersihkan label dan group_id dengan ahli/penyuluh (terutama foto mirip/tanaman sama).
- [ ] Tambah dataset agar cukup untuk split 70/15/15 yang representatif.
- [ ] Jalankan notebook: split 70/15/15 group-aware, tanpa group leakage.
- [ ] Latih transfer learning PyTorch (EfficientNet-B0/MobileNetV2) + augmentasi rotasi/flip/brightness.
- [ ] Evaluasi: confusion matrix, classification report; periksa K2/K4 yang salah terbaca sehat.
- [ ] Simpan artefak model `.pt` dan `labels.json`.
- [ ] Tentukan threshold confidence untuk hasil "tidak pasti".
- [ ] Dokumentasikan versi/model card sederhana.

## Fase 3 - Backend Django
- [ ] Buat model database: User/Admin, InformasiPenyakit, GambarIdentifikasi, HasilIdentifikasi, Riwayat.
- [x] Implementasi upload gambar dan validasi format/ukuran dasar.
- [x] Implementasi service inferensi AI di Django (`src/predict.py` terhubung).
- [x] Implementasi logika hasil: kategori, gejala, saran, confidence, disclaimer.
- [x] Implementasi penanganan hasil tidak meyakinkan (flag uncertain) dan fallback marking.
- [ ] Implementasi autentikasi admin dan pembatasan akses.
- [ ] Implementasi CRUD informasi penyakit dan saran tindak lanjut.
- [ ] Implementasi riwayat identifikasi (jika fitur akun aktif).

## Fase 4 - Frontend
- [x] Buat halaman beranda awal (hero, fitur, cara kerja, kategori, disclaimer).
- [x] Buat halaman unggah gambar dengan preview dan pesan validasi.
- [x] Buat halaman hasil identifikasi dengan confidence, saran, marking area, dan disclaimer.
- [x] Tampilkan disclaimer pada halaman awal dan halaman hasil.
- [ ] Buat halaman informasi penyakit blas.
- [ ] Buat antarmuka admin untuk pengelolaan konten.
- [x] Dasar responsif mobile/desktop pada halaman utama.

## Fase 5 - Keamanan, Kualitas, Operasional
- [ ] Validasi keamanan upload file (ekstensi, MIME, ukuran, penyimpanan aman).
- [ ] Tambah logging error proses upload/inferensi.
- [ ] Tulis test untuk validasi upload, inferensi, dan view utama.
- [ ] Uji performa identifikasi; target awal ~10 detik.
- [ ] Uji kompatibilitas browser modern.
- [ ] Dokumentasikan cara run, migrate, test, dan deploy.

## Fase 6 - Rilis MVP
- [ ] Verifikasi semua kebutuhan fungsional KF-01 s.d. KF-12.
- [ ] Review konten gejala/saran oleh penyuluh/ahli.
- [ ] Siapkan data awal informasi penyakit.
- [ ] Jalankan UAT dengan sampel pengguna petani.
- [ ] Perbaiki feedback dan rilis MVP.
