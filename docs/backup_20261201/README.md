# SIPADI

**SIPADI (Sistem Identifikasi Penyakit Blas Padi)** adalah aplikasi web untuk membantu petani melakukan identifikasi awal gejala penyakit blas pada tanaman padi melalui gambar daun dan bagian batang/leher malai.

> Hasil sistem bersifat identifikasi awal, bukan diagnosis pasti. Konfirmasi ke penyuluh/ahli pertanian tetap dianjurkan bila diperlukan.

## Ringkasan
- **Input:** gambar daun/batang/leher malai padi.
- **Proses:** validasi gambar + klasifikasi citra AI.
- **Output:** kategori kondisi, informasi gejala, confidence (jika tersedia), saran tindak lanjut umum, disclaimer.
- **Pengguna:** petani, admin, penyuluh/ahli pertanian.

## Fitur MVP
- Beranda dan petunjuk penggunaan.
- Unggah dan validasi gambar.
- Identifikasi gejala blas berbasis AI.
- Tampilan hasil identifikasi dan penanganan hasil tidak pasti.
- Informasi penyakit blas.
- Login admin dan pengelolaan informasi penyakit/saran.
- Riwayat identifikasi (opsional, jika fitur akun diterapkan).

## Kategori Awal
| Kode | Kategori |
|---|---|
| K1 | Daun padi sehat |
| K2 | Daun padi dengan gejala blas |
| K3 | Bagian batang/leher malai sehat |
| K4 | Bagian batang/leher malai dengan gejala blas |

## Rencana Teknologi
- **Backend:** Python, Django
- **Database:** MySQL
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **AI/Citra:** PyTorch, torchvision, Pillow, scikit-learn
- **Tools:** Git, VS Code/Kiro, MySQL Workbench

## Struktur Dokumen
- `data kebutuhan/ANALISIS KEBUTUHAN SISTEM SIPADI.docx` - sumber analisis kebutuhan.
- `REQUIREMENTS.txt` - kebutuhan teknis implementasi (program, library, framework, tools, konfigurasi).
- `TODO.md` - checklist pengembangan bertahap.
- `data-gambar/labels.csv` - label/groupping dataset gambar.
- `notebooks/sipadi_blas_training.ipynb` - notebook training PyTorch (split 70/15/15 group-aware, evaluasi, export model).

## Batasan
- Fokus pada identifikasi awal penyakit blas padi.
- Tidak memberikan diagnosis pasti.
- Tidak memberikan dosis atau rekomendasi pestisida spesifik.
- Kualitas hasil bergantung pada kualitas gambar dan dataset.

## Status
Dokumentasi awal tersedia. Implementasi aplikasi belum dimulai di repository ini.
