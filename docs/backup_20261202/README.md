# SIPADI

**SIPADI (Sistem Identifikasi Penyakit Daun Padi)** adalah aplikasi web Django untuk membantu petani melakukan **identifikasi awal** penyakit padi dari **foto daun** menggunakan klasifikasi citra berbasis AI.

> Hasil sistem bersifat identifikasi awal, bukan diagnosis pasti. Sistem tidak memberikan dosis atau rekomendasi pestisida spesifik. Konfirmasi ke penyuluh/ahli pertanian tetap dianjurkan.

## Ringkasan
- **Input:** foto daun padi (JPG/JPEG/PNG).
- **Proses:** validasi gambar + klasifikasi citra AI (8 kelas).
- **Output:** nama penyakit/kondisi, persentase kepercayaan, 2-3 kemungkinan teratas, informasi penanganan umum, status "hasil tidak pasti" bila di bawah ambang/keyakinan rendah/kelas 6, disclaimer.
- **Pengguna:** petani, admin, penyuluh/ahli pertanian.

## Fitur MVP (target)
- Beranda dan petunjuk pengambilan foto daun.
- Unggah dan validasi gambar.
- Identifikasi AI 8 kelas daun padi.
- Tampilan hasil identifikasi dan penanganan hasil tidak pasti.
- Informasi penyakit per kelas (gejala, penyebab, pencegahan umum, kapan menghubungi penyuluh) yang dikelola admin.
- Login admin.
- Riwayat identifikasi (opsional).

## Label Kelas (nomor tetap)
| No | Label | Nama ilmiah/Inggris | Catatan |
|---:|---|---|---|
| 0 | Padi sehat | Healthy leaf | |
| 1 | Hawar daun bakteri | Bacterial Leaf Blight | |
| 2 | Bercak cokelat | Brown Spot | |
| 3 | Hawar pelepah | Sheath Blight | Gejala pada daun/pelepah; fokus input foto daun |
| 4 | Tungro | Tungro | |
| 5 | Bercak cokelat sempit | Narrow Brown Leaf Spot | |
| 6 | Gambar tidak sesuai / gejala tidak dikenali | Out-of-scope / Unknown | Bukan daun padi, buram/tidak layak, atau gejala di luar daftar |
| 7 | Blas | Leaf Blast | Fokus daun; blas leher malai di luar cakupan versi ini |

## Pemetaan dari Versi Lama
| Kode Lama | Deskripsi Lama | Status Baru |
|---|---|---|
| K1 | Daun padi sehat | Dipetakan ke label **0** |
| K2 | Daun padi dengan gejala blas | Dipetakan ke label **7** |
| K3 | Bagian batang/leher malai sehat | Di luar cakupan versi ini; pengembangan lanjutan |
| K4 | Bagian batang/leher malai dengan gejala blas | Di luar cakupan versi ini; pengembangan lanjutan |

## Batasan
- Identifikasi awal dari foto daun padi, bukan diagnosis pasti.
- Tidak memberikan dosis atau rekomendasi pestisida spesifik.
- Kualitas hasil bergantung pada kualitas gambar, dataset, dan domain data.
- Kategori batang/leher malai (K3/K4 lama) tidak termasuk versi ini.

## Teknologi (rencana/terpasang)
- **Backend:** Python, Django
- **Database:** SQLite (pengembangan awal); MySQL ditinjau untuk deployment
- **Frontend:** HTML, CSS, JavaScript, Bootstrap
- **AI/Citra:** PyTorch, torchvision, Pillow, scikit-learn
- **Tools:** Git, VS Code/Kiro

## Struktur Penting
- `DATA KEBUTUHAN/ANALISIS KEBUTUHAN SISTEM SIPADI.docx` - dokumen analisis kebutuhan sumber (tidak ditimpa).
- `docs/PERUBAHAN_KEBUTUHAN_SIPADI.md` - ringkasan perubahan kebutuhan dan teks pengganti untuk .docx.
- `docs/backup_20261201/` - cadangan dokumen sebelum revisi.
- `REQUIREMENTS.txt` - kebutuhan teknis dengan ID (FR/NFR/DR/AR).
- `TODO.md` - rencana kerja bertahap.
- `data-gambar/` - dataset sumber (tidak dipindah/diubah oleh skrip persiapan).
- `scripts/prepare_dataset.py` - skrip persiapan dataset (dry-run default workflow, seed 42, total 500).
- `scripts/dataset_mapping.json` - mapping folder sumber -> label/status/lisensi.
- `dataset/` - output persiapan (saat ini hanya `manifest.csv` dari dry-run; belum ada copy gambar).
- `reports/` - laporan dry-run (`dataset_report.md`, `dataset_report.csv`).
- `notebooks/` - notebook pelatihan (perlu penyesuaian scope baru).
- `artifacts/` - artefak model lama (scope blas lama; perlu diganti setelah pelatihan baru).
- `src/predict.py` - service inferensi (kode belum diubah pada revisi kebutuhan ini).

## Persiapan Dataset (dry-run)
```powershell
.\padi\Scripts\Activate.ps1
python scripts\prepare_dataset.py --dry-run --seed 42 --total-samples 500 --allow-empty-labels
```
- Default `--include-augmented false`; augmentasi bawaan tidak dipakai.
- Label kosong membuat skrip gagal kecuali `--allow-empty-labels` (hanya uji alur, peringatan keras).
- **Jangan jalankan tanpa `--dry-run`** sampai dataset dinyatakan lengkap dan disetujui.

## Menjalankan (Windows, pengembangan)
```powershell
.\padi\Scripts\Activate.ps1
python manage.py migrate
python manage.py runserver 8000
```

## Status
Revisi analisis kebutuhan/dokumentasi untuk scope 8 kelas daun padi. **Kode aplikasi, model, database, dan konfigurasi belum diubah**; lihat `TODO.md` fase berikutnya. Angka akurasi tidak dicantumkan sebelum ada hasil evaluasi (TBD).