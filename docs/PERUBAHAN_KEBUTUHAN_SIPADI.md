# Ringkasan Perubahan Kebutuhan SIPADI

**Tanggal:** 2026-12-01  
**Status:** Draft revisi kebutuhan (Tahap 1) - **tanpa perubahan kode/model/database/konfigurasi aplikasi**  
**Sumber lama:** `DATA KEBUTUHAN/ANALISIS KEBUTUHAN SISTEM SIPADI.docx`, `REQUIREMENTS.txt`, `TODO.md`, `README.md`  
**Cadangan:** `docs/backup_20261201/`

## 1. Tujuan Revisi
Mengubah ruang lingkup SIPADI dari "identifikasi penyakit blas padi (K1-K4, daun/batang/leher malai)" menjadi "identifikasi awal beberapa penyakit padi dari foto daun (8 kelas)".

## 2. Keputusan Perubahan yang Diadopsi

### A. Ruang Lingkup dan Prinsip
- Identifikasi awal dari foto daun padi; **bukan diagnosis pasti**.
- **Tanpa dosis atau rekomendasi pestisida spesifik**; penanganan bersifat umum dan mengarahkan ke penyuluh/ahli pertanian.
- Pengguna: petani, admin, penyuluh/ahli pertanian.

### B. Label Kelas Baru (nomor tetap)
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

**Definisi kelas 6:** foto bukan daun padi, foto buram/tidak layak, atau daun padi dengan gejala di luar daftar penyakit.

### C. Pemetaan Lama -> Baru
| Kode Lama | Deskripsi Lama | Status Baru |
|---|---|---|
| K1 | Daun padi sehat | **0 Padi sehat** |
| K2 | Daun padi dengan gejala blas | **7 Blas (Leaf Blast)** |
| K3 | Bagian batang/leher malai sehat | **Di luar cakupan versi ini** (pengembangan lanjutan) |
| K4 | Bagian batang/leher malai dengan gejala blas | **Di luar cakupan versi ini** (pengembangan lanjutan) |
| bukan_blas (lama) | Gambar tidak sesuai/tidak blas | Kandidat ke **6** setelah review definisi baru |

## 3. Kebutuhan Data (Ringkasan)
- Dataset lama 6 folder blas perlu dipetakan ulang/diganti.
- Sumber publik rencana (verifikasi lisensi wajib):
  - RiceLeafBD Dhaka/Savar (Mendeley, doi: 10.17632/sjkptpgv79.1): Blast, Narrow Brown Spot, Sheath Blight, Tungro, Normal Leaf.
  - RiceLeafBD Sylhet/Dhaka (Mendeley, doi: 10.17632/kx9rx8p2mz.1): Healthy, Bacterial Leaf Blight, Brown Spot, Tungro.
  - UCI Rice Leaf Diseases (id 486): folder leaf smut sebagai contoh kelas 6.
  - Data kelas 6 tambahan dikumpulkan sendiri.
  - Foto lapangan lokal Lombok Tengah bila tersedia.
- Struktur target: `dataset/{train,val,test}/{0..7}/` atau manifest CSV setara.
- Split stratified 70/15/15, group-aware bila ada seri foto; pemeriksaan duplikat/gambar rusak; pencatatan sumber/lisensi per kelas.
- Penanganan ketidakseimbangan kelas: augmentasi/weighting/sampling (dicatat di eksperimen).
- Risiko domain shift (Bangladesh vs Indonesia) + mitigasi: data lokal, evaluasi terpisah data lokal, augmentasi realistis, batasan dicatat.

## 4. Keputusan Arsitektur AI (Dicatat, Belum Dikerjakan)
- Model: klasifikasi gambar PyTorch transfer learning ImageNet; kandidat MobileNetV3, EfficientNet-B0, ResNet-50; pilih terbaik lewat perbandingan uji.
- **U-Net tidak dipakai untuk klasifikasi** (U-Net = segmentasi; dataset tidak punya mask). Segmentasi tingkat keparahan = pengembangan lanjutan opsional.
- Ambang kepercayaan awal **0,70 (configurable)**: jika prob tertinggi < ambang atau hasil kelas 6, tampilkan "hasil tidak pasti" dan saran memotret ulang.
- Metrik evaluasi: akurasi, precision/recall/F1 per kelas, confusion matrix. Target kuantitatif: **TBD** setelah baseline.

## 5. Peta Revisi Dokumen .docx (Teks Pengganti Siap Salin)

Dokumen sumber: `DATA KEBUTUHAN/ANALISIS KEBUTUHAN SISTEM SIPADI.docx`. **Jangan ditimpa**; salin bagian di bawah ke dokumen .docx saat revisi manual.

### Bagian 1 - Judul & Gambaran Umum
**Ganti judul/subjudul:**
> ANALISIS KEBUTUHAN SISTEM SIPADI  
> Sistem Identifikasi Penyakit Daun Padi

**Ganti paragraf gambaran umum:**
> SIPADI (Sistem Identifikasi Penyakit Daun Padi) adalah sistem berbasis web untuk membantu petani melakukan identifikasi awal penyakit padi dari foto daun. Sistem menggunakan klasifikasi citra berbasis AI untuk menganalisis gambar daun yang diunggah pengguna. Hasil ditampilkan sebagai identifikasi awal (bukan diagnosis pasti), meliputi label kondisi/penyakit, tingkat kepercayaan, kemungkinan teratas, informasi penanganan umum, dan disclaimer. Sistem tidak memberikan dosis atau rekomendasi pestisida spesifik dan mengarahkan pengguna ke penyuluh/ahli pertanian bila diperlukan.

### Bagian 2 - Tujuan
**Ganti poin tujuan:**
1. Membantu petani melakukan identifikasi awal penyakit padi dari foto daun.
2. Menyediakan sistem identifikasi berbasis gambar yang mudah digunakan.
3. Menampilkan informasi gejala, penyebab, pencegahan umum, dan kapan menghubungi penyuluh.
4. Memberikan penanganan awal umum yang aman (tanpa dosis/pestisida spesifik).
5. Menangani hasil tidak pasti/gambar tidak sesuai dengan saran foto ulang atau konsultasi.

### Bagian 4 - Fitur Utama (MVP)
- Halaman beranda dan petunjuk foto daun.
- Unggah dan validasi gambar (format, MIME, ukuran).
- Identifikasi AI 8 kelas daun padi.
- Tampilan hasil: label, confidence, top-3, disclaimer.
- Penanganan hasil tidak pasti (confidence < 0,70 atau kelas 6).
- Informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan hubungi penyuluh).
- Login admin dan CRUD konten informasi penyakit/saran.
- Riwayat identifikasi (opsional).

### Bagian 5 - Jenis Gambar yang Diproses
**Ganti tabel kategori K1-K4 dengan:**

| No | Label | Nama Inggris/Ilmiah | Catatan |
|---:|---|---|---|
| 0 | Padi sehat | Healthy leaf | |
| 1 | Hawar daun bakteri | Bacterial Leaf Blight | |
| 2 | Bercak cokelat | Brown Spot | |
| 3 | Hawar pelepah | Sheath Blight | Gejala pada daun/pelepah; fokus foto daun |
| 4 | Tungro | Tungro | |
| 5 | Bercak cokelat sempit | Narrow Brown Leaf Spot | |
| 6 | Gambar tidak sesuai / gejala tidak dikenali | Out-of-scope / Unknown | Bukan daun padi, buram/tidak layak, gejala luar daftar |
| 7 | Blas | Leaf Blast | Fokus daun; blas leher malai luar cakupan |

**Tambahkan pemetaan lama:**
| Kode Lama | Deskripsi | Status |
|---|---|---|
| K1 | Daun padi sehat | 0 |
| K2 | Daun padi gejala blas | 7 |
| K3 | Batang/leher malai sehat | Di luar cakupan versi ini |
| K4 | Batang/leher malai gejala blas | Di luar cakupan versi ini |

### Bagian 6 - Hasil Identifikasi
**Ganti isi:**
- Gambar yang diunggah.
- Label hasil (0-7) dan nama penyakit/kondisi.
- Persentase kepercayaan dan 2-3 kemungkinan teratas.
- Informasi gejala, penyebab, pencegahan umum, kapan menghubungi penyuluh.
- Saran tindak lanjut umum (tanpa dosis/pestisida spesifik).
- Status "hasil tidak pasti" bila confidence < 0,70 atau kelas 6, dengan saran foto ulang.
- Disclaimer: identifikasi awal, bukan diagnosis pasti.

### Bagian 8 - Kebutuhan Perangkat Lunak
**Perbarui baris AI/database:**
- AI/Citra: PyTorch, torchvision, Pillow, scikit-learn (transfer learning klasifikasi; bukan U-Net untuk klasifikasi).
- Database: SQLite (dev awal) / MySQL 8.0+ (deployment, ditinjau). Hapus klaim TensorFlow sebagai pilihan setara tanpa keputusan; catat PyTorch sebagai stack terpilih untuk eksperimen.

### Bagian 9 - Kebutuhan Fungsional
**Ganti tabel KF lama dengan FR:**

| ID | Kebutuhan Fungsional |
|---|---|
| FR-01 | Sistem menampilkan beranda, disclaimer, dan petunjuk foto daun. |
| FR-02 | Pengguna dapat mengunggah foto daun padi (JPG/JPEG/PNG). |
| FR-03 | Sistem memvalidasi format, MIME, ukuran, dan kelayakan gambar server-side. |
| FR-04 | Sistem memproses gambar dengan model klasifikasi 8 kelas. |
| FR-05 | Sistem menampilkan label, confidence, top-3, dan disclaimer. |
| FR-06 | Sistem menampilkan informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan hubungi penyuluh). |
| FR-07 | Sistem menampilkan "hasil tidak pasti" jika confidence < 0,70 atau kelas 6. |
| FR-08 | Sistem menampilkan penanganan umum tanpa dosis/pestisida spesifik. |
| FR-09 | Admin dapat login dan mengelola konten informasi penyakit/saran. |
| FR-10 | Sistem dapat menyimpan riwayat identifikasi (opsional). |
| FR-11 | Sistem menangani error upload/inferensi dengan pesan ramah dan logging. |
| FR-12 | Sistem menyediakan konfigurasi ambang confidence dan path model. |

### Bagian 10 - Kebutuhan Nonfungsional
- NFR-01 Usability: UI sederhana, mobile-friendly.
- NFR-02 Performa: target TBD setelah baseline (jangan tetapkan angka final tanpa uji).
- NFR-03 Kompatibilitas: browser modern desktop/mobile.
- NFR-04 Keamanan: validasi upload, CSRF, auth admin, env secret.
- NFR-05 Keandalan: error handling/logging.
- NFR-06 Maintainability: modular, testable.
- NFR-07 Evaluasi model: akurasi, precision, recall, F1 per kelas, confusion matrix; target kuantitatif TBD.
- NFR-08 Data governance: sumber/lisensi dataset tercatat.
- NFR-09 Explainability sederhana: top-k + confidence + disclaimer.

### Bagian 11 - Rancangan Awal Data
Tambahkan/ubah entitas:
- `DiseaseClass`/konten penyakit: id kelas 0-7, nama, nama ilmiah, gejala, penyebab, pencegahan umum, kapan hubungi penyuluh, saran umum, disclaimer.
- `ImageIdentification`: file, metadata, waktu unggah, pengguna/sesi.
- `PredictionResult`: predicted_label, confidence, top_k_json, is_uncertain, model_version, created_at.
- `IdentificationHistory` (opsional): relasi pengguna dan hasil; perlu strategi migrasi data lama K1-K4.

### Bagian 12 - Batasan Sistem
- Fokus identifikasi awal foto daun padi.
- Bukan diagnosis pasti.
- Tidak memberikan dosis atau rekomendasi pestisida spesifik.
- K3/K4 batang/leher malai di luar cakupan versi ini.
- Kualitas hasil bergantung pada kualitas gambar, dataset, dan domain data.
- U-Net tidak digunakan untuk klasifikasi; segmentasi tingkat keparahan adalah pengembangan lanjutan.

### Bagian 13 - Kesimpulan
> SIPADI direvisi menjadi sistem identifikasi awal penyakit daun padi berbasis web dengan 8 kelas (0-7). Sistem menggunakan Django dan PyTorch transfer learning untuk klasifikasi citra, dengan keluaran berupa label, confidence, top-3, penanganan hasil tidak pasti, dan informasi penanganan umum tanpa dosis pestisida spesifik. Dokumen ini menjadi dasar pembaruan dataset, pelatihan model, perubahan aplikasi, dan pengujian.

## 6. Dampak ke Artefak Teknis (Belum Dikerjakan)
| Artefak | Status Saat Ini | Tindakan Fase Berikutnya |
|---|---|---|
| `src/predict.py` | Masih logika/label lama | Update ke 8 kelas, threshold 0,70, top-3, kelas 6 |
| `artifacts/labels.json`, `*.pt` | 5 kelas lama K1-K4+bukan_blas | Ganti setelah training baru |
| `data-gambar/labels.csv` | 25 baris, format lama | Arsipkan; buat manifest baru |
| `notebooks/sipadi_blas_training.ipynb` | Training blas lama | Buat/update pipeline 8 kelas |
| Model DB Django | Belum disesuaikan untuk 8 kelas | Migrasi skema Fase 4 |
| UI/templates | Konten blas lama | Revisi Fase 4 |

## 7. Keputusan & Temuan Baru (Persiapan Dataset, dry-run)
- `data-gambar/Rice` tetap **TBD/EXCLUDE** sampai verifikasi visual manual. Inspeksi programatik sampel acak (PIL, seed 42) plausibel sebagai gambar umum/tidak khas daun hijau sakit jelas, tetapi **bukan bukti label**.
- Riwayat lama K1-K4: **arsip read-only**.
- Upload awal: JPG/PNG, maks ~5MB, resize server-side; performa **TBD**.
- Lombok Tengah: **opsional, tidak menghambat**; target volume setelah model awal.
- Input: **foto daun atau pelepah daun dengan gejala terlihat jelas** (hawar pelepah di pelepah).
- Dataset awal prototipe: **500 gambar** (keterbatasan perangkat), split 70/15/15, seed 42, tanpa copy sampai dataset lengkap.
- Aturan alokasi baru: **label kosong tidak menerima redistribusi kuota**; skrip gagal kecuali `--allow-empty-labels` (uji alur, peringatan keras).
- Dry-run 2026-12-01 (terbaru): Sylhet BLB root dipetakan ke label 1 (TBD dihapus; dua sumber diizinkan, dedup MD5+phash). Bobot sumber dikonfigurasi `source_weights`: label 0 & 4 = Sylhet 70% : g7tcwvshff 30% (g7tcwvshff punya riwayat duplikat lintas label Healthy/Tungro); label lain seimbang round-robin. Hasil: bersih 945/673/350/0/750/0/0/590; terpilih 100/label berdata (0,1,2,4,7), total 500; label 3,5,6 KOSONG. Komposisi: 0=70 Sylhet+30 g7tcwvshff, 1=100 g7tcwvshff, 2=100 Sylhet, 4=70 Sylhet+30 g7tcwvshff, 7=100 g7tcwvshff. Duplikat lintas label: 0-4=59, 2-4=1 (120 baris, hapus dari semua label). RiceLeafBD Savar (sjkptpgv79) direncanakan di `data-gambar/RiceLeafBD_Savar` untuk Sheath Blight->3, Narrow Brown Spot->5; tunggu instruksi pemetaan. **Tidak ada file disalin**.
- Aturan wajib: augmentasi bawaan tidak dipakai sampling; augmentasi ikut gambar asal dan tidak boleh lintas split. Lisensi publik diverifikasi manual dan dicatat.

## 8. Pertanyaan Terbuka
1. Hasil verifikasi visual `data-gambar/Rice` (EXCLUDE/kandidat 0/kandidat 6)?
2. Sumber data untuk kelas kosong 2,3,5,6?
3. Status lisensi manual untuk 10.17632/g7tcwvshff.1 dan dataset publik lain?
4. Lokasi dataset lama 6 folder yang akan dicari pengguna?
5. Batas operasional kelas 3 Sheath Blight untuk foto daun/pelepah yang terlihat jelas?
