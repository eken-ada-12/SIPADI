# Audit Cakupan 10 Penyakit SIPADI

- Tanggal audit: 2026-12-08
- Mode: **BACA SAJA** (tidak mengubah kode/data/model/database)
- Workspace: `D:\workshop\SIPADI`
- Metode: verifikasi ulang dari file/DB/kode/artefak aktual (bukan salin laporan lama)

## 1. Ringkasan

**5 dari 10 penyakit terakomodasi penuh, 0 sebagian, 5 tidak ada.**

- Terakomodasi penuh (kelas model + data train/val/test + entri DB + muncul di UI + metrik test): #1 Blas, #2 Bercak cokelat, #3 Hawar pelepah, #6 Hawar daun bakteri, #8 Tungro.
- Tidak ada (tidak ada kelas model/data/DB/UI/metrik): #4 Gosong palsu, #5 Busuk batang, #7 Bercak garis bakteri, #9 Kerdil rumput, #10 Kerdil hampa.
- Kelas tambahan (di luar 10 acuan): label 0 Padi sehat (non-penyakit) dan label 5 Bercak cokelat sempit / Narrow Brown Leaf Spot (penyakit jamur; bukan salah satu dari 10 acuan dan **bukan** Bercak garis bakteri).

## 2. Tabel A - Pemetaan 10 Penyakit Acuan

| Penyakit (acuan) | Penyebab | label_id (class_names.json) | Kelas model? | Train/Val/Test (aktual) | Ada di DB Penyakit? | Ada di UI? | F1 test (seed43) | Status |
|---|---|---:|---|---:|---|---|---:|---|
| 1. Blas | Jamur | 7 (index 6) | Ya | 50/11/10 (71) | Ya, label_id=7 `Blas (Leaf Blast)` draft | Ya (home+umpan balik) | 0.7619 (P=0.7273 R=0.8000 n=10) | TERAKOMODASI PENUH |
| 2. Bercak cokelat | Jamur | 2 (index 2) | Ya | 50/11/10 (71) | Ya, label_id=2 `Bercak cokelat (Brown Spot)` draft | Ya | 0.9524 (P=0.9091 R=1.0000 n=10) | TERAKOMODASI PENUH |
| 3. Hawar pelepah | Jamur | 3 (index 3) | Ya | 50/11/11 (72) | Ya, label_id=3 `Hawar pelepah (Sheath Blight)` draft | Ya | 0.8462 (P=0.7333 R=1.0000 n=11) | TERAKOMODASI PENUH |
| 4. Gosong palsu | Jamur | - | Tidak | 0/0/0 | Tidak | Tidak | - | TIDAK ADA |
| 5. Busuk batang | Jamur | - | Tidak | 0/0/0 | Tidak | Tidak | - | TIDAK ADA |
| 6. Hawar daun bakteri | Bakteri | 1 (index 1) | Ya | 50/11/11 (72) | Ya, label_id=1 `Hawar daun bakteri (Bacterial Leaf Blight)` draft | Ya | 0.8000 (P=0.8889 R=0.7273 n=11) | TERAKOMODASI PENUH |
| 7. Bercak garis bakteri | Bakteri | - | Tidak | 0/0/0 | Tidak | Tidak | - | TIDAK ADA |
| 8. Tungro | Virus | 4 (index 4) | Ya | 50/11/11 (72) | Ya, label_id=4 `Tungro` draft | Ya | 0.6957 (P=0.6667 R=0.7273 n=11) | TERAKOMODASI PENUH |
| 9. Kerdil rumput | Virus | - | Tidak | 0/0/0 | Tidak | Tidak | - | TIDAK ADA |
| 10. Kerdil hampa | Virus | - | Tidak | 0/0/0 | Tidak | Tidak | - | TIDAK ADA |

## 3. Bukti per Langkah A

### A1. Label model (`models/class_names.json`)
- index 0, label_id 0, "Padi sehat"
- index 1, label_id 1, "Hawar daun bakteri (Bacterial Leaf Blight)"
- index 2, label_id 2, "Bercak cokelat (Brown Spot)"
- index 3, label_id 3, "Hawar pelepah (Sheath Blight)"
- index 4, label_id 4, "Tungro"
- index 5, label_id 5, "Bercak cokelat sempit (Narrow Brown Leaf Spot)"
- index 6, label_id 7, "Blas (Leaf Blast)"

Tidak ada entri untuk penyakit #4,#5,#7,#9,#10. Label 6 dipakai sebagai status OOD/ambang, bukan kelas terlatih (`ml/config.py`, `ml/ood.py`).

### A2. Dataset aktual (hitung ulang)
Jumlah file aktual `dataset/<split>/<label>` (total 500, tidak ada folder label 6):
- 0: train 50, val 11, test 10, total 71
- 1: 50/11/11/72
- 2: 50/11/10/71
- 3: 50/11/11/72
- 4: 50/11/11/72
- 5: 50/11/10/71
- 7: 50/11/10/71

`dataset/manifest.csv`: 6633 baris; 500 selected, 5751 not_selected, 382 rejected. Baris selected konsisten dengan jumlah file aktual per label/split. Distribusi selected per sumber (manifest):
- 0: g7tcwvshff1=23, kx9rx8p2mz1=24, sjkptpgv79=24
- 1: g7tcwvshff1=22, kx9rx8p2mz1=50
- 2: kx9rx8p2mz1=71
- 3: sjkptpgv79=72
- 4: g7tcwvshff1=24, kx9rx8p2mz1=24, sjkptpgv79=24
- 5: sjkptpgv79=71
- 7: g7tcwvshff1=35, sjkptpgv79=36

Sumber mentah terpetakan (`scripts/dataset_mapping.json`, APPROVED_CANDIDATE; hitung rekursif): Healthy (771 nested/252/834), Bacterial Leaf Blight (262/422), Brown Spot (356), Sheath_Blight (626), Tungro (298/530/494), Narrow_Brown_Spot (476), Blast (592 nested/720). Tidak ada folder/sumber untuk #4 Gosong palsu, #5 Busuk batang, #7 Bercak garis bakteri, #9 Kerdil rumput, #10 Kerdil hampa. `data-gambar/Rice/*` = TBD; folder augmented = EXCLUDE.

### A3. DB + migrasi seed
Query ORM `core.models.Penyakit` (db.sqlite3): 7 baris, semua draft (label_id 0,1,2,3,4,5,7). `core/migrations/0002_seed_penyakit.py` men-seed 0,1,2,3,4,5,7 saja. Tidak ada entri #4/#5/#7/#9/#10.

### A4. UI/template
- `core/views.py:108-116`: kategori home memuat 0,1,2,3,4,5,7.
- `core/forms.py:43-45`: umpan balik hanya label_id_in [0,1,2,3,4,5,7].
- `core/templates/core/hasil.html`: menampilkan prediksi/penyakit/top-3/status retake/tidak yakin; tidak ada penyakit #4,#5,#7/#9/#10.
- Pencarian string gosong/busuk batang/bercak garis/kerdil rumput/kerdil hampa/false smut/stem rot/leaf streak/grassy stunt/ragged stunt pada `core/`,`ml/`,`scripts/`,`docs/`,`README.md`,`TODO.md` tidak menemukan kecocokan.

### A5. Metrik test (seed43, `reports/per_class_seed43_test.csv`)

| label_id | Nama | Precision | Recall | F1 | Support |
|---:|---|---:|---:|---:|---:|
| 0 | Padi sehat | 0.7000 | 0.7000 | 0.7000 | 10 |
| 1 | Hawar daun bakteri (BLB) | 0.8889 | 0.7273 | 0.8000 | 11 |
| 2 | Bercak cokelat (Brown Spot) | 0.9091 | 1.0000 | 0.9524 | 10 |
| 3 | Hawar pelepah (Sheath Blight) | 0.7333 | 1.0000 | 0.8462 | 11 |
| 4 | Tungro | 0.6667 | 0.7273 | 0.6957 | 11 |
| 5 | Bercak cokelat sempit (NBS) | 0.8000 | 0.4000 | 0.5333 | 10 |
| 7 | Blas (Leaf Blast) | 0.7273 | 0.8000 | 0.7619 | 10 |

Ringkasan seed43 test: accuracy 0.7671, macro-F1 0.7556 (`reports/evaluasi_model.md`). Tidak ada metrik untuk #4,#5,#7,#9,#10.

## 4. Tabel B - Kecocokan Nama

| Nama acuan | Nama class_names.json | Nama sumber data (folder/mapping) | Nama DB | Kecocokan | Catatan |
|---|---|---|---|---|---|
| Blas (jamur) | Blas (Leaf Blast) (7) | Rice Blast / Blast | Blas (Leaf Blast) | Cocok | Sinonim: Blas=Leaf Blast=Rice Blast. UI menampilkan "Blas (daun)". |
| Bercak cokelat (jamur) | Bercak cokelat (Brown Spot) (2) | Brown Spot | Bercak cokelat (Brown Spot) | Cocok |  |
| Hawar pelepah (jamur) | Hawar pelepah (Sheath Blight) (3) | Sheath_Blight | Hawar pelepah (Sheath Blight) | Cocok |  |
| Gosong palsu (jamur) | - | - | - | Tidak ada | Tidak ditemukan. |
| Busuk batang (jamur) | - | - | - | Tidak ada | Tidak ditemukan. |
| Hawar daun bakteri (bakteri) | Hawar daun bakteri (Bacterial Leaf Blight) (1) | Bacterial Leaf Blight | Hawar daun bakteri (BLB) | Cocok |  |
| Bercak garis bakteri (bakteri) | - | - | - | Tidak ada | **JANGAN disamakan dengan label 5.** |
| Tungro (virus) | Tungro (4) | Tungro / Tungro Virus | Tungro | Cocok | Variasi nama sumber dipetakan ke label 4. |
| Kerdil rumput (virus) | - | - | - | Tidak ada | Tidak ditemukan. |
| Kerdil hampa (virus) | - | - | - | Tidak ada | Tidak ditemukan. |

### Kelas non-acuan dalam sistem

| Kelas sistem | label_id | Di daftar 10 acuan? | Catatan |
|---|---:|---|---|
| Padi sehat / Healthy leaf | 0 | Tidak (non-penyakit) | Ada model/data/DB/UI/metrik. |
| Bercak cokelat sempit / Narrow Brown Leaf Spot | 5 | Tidak | Ada model/data/DB/UI/metrik. DB menyebut jamur. **Bukan Bercak garis bakteri** (acuan #7, bakteri). Nama ilmiah patogen tidak tertulis di repo (TIDAK TERBUKTI). |

## 5. Temuan C - Skenario Penyakit Tidak Terakomodasi

### C1. Perilaku sistem (kode)
- Model closed-set 7 kelas (`ml/config.py:9-21`, `ml/predict.py`) hanya dapat mengeluarkan label 0/1/2/3/4/5/7; tidak bisa memprediksi label penyakit baru.
- Gambar penyakit tak terakomodasi bisa dipaksa ke salah satu kelas existing bila fitur visual mirip. Gate OOD (`ml/ood.py:112-153`) menahan hanya pada sinyal lemah (energy rendah, entropy tinggi/max_prob rendah, blur/gelap/terang/green_fraction rendah) — heuristik, bukan detektor penyakit tak dikenal tervalidasi.
- `core/services.py:42-51`: ada OOD reason => status `tidak_yakin`, label_id None.
- `ml/multifoto.py`: <2 foto valid => `perlu_retake`; top-1 beda antar foto valid (>0.50) => inconsistent/`tidak_yakin`.

Risiko (dugaan desain closed-set, bukan bukti empiris pada 5 penyakit): penyakit tak terakomodasi yang mirip kelas existing dapat salah dipetakan dengan confidence sedang/tinggi.

### C2. Uji nyata (gambar tersedia)
Perintah: `.\padi\Scripts\python.exe -c "from ml.predict import Predictor; ..."` (model `models/best_model.pth`).
- `dataset/test/0/20241114_151440__93db061aaa.jpg` (sehat): pred 0, conf 0.9724, OOD False, unknown False.
- `dataset/test/7/IMG20241103121501__4c605f75c0.jpg` (blas): pred None, conf 0.2875, OOD True, unknown True, reason "Model tidak yakin dengan isi gambar."
- `dataset/test/5/IMG_20241031_123822__bead03e16b.jpg` (NBS): pred None, conf 0.5262, OOD False, unknown True, reason "Confidence model di bawah ambang yang ditetapkan."

Tidak ada gambar contoh penyakit #4,#5,#7,#9,#10 di workspace. Perilaku pada 5 penyakit tersebut: **TIDAK TERBUKTI**.

### C3. OOD/multifoto
OOD ditujukan untuk sinyal lemah/kualitas buruk, bukan penyakit baru. Kalibrasi val 77 gambar (`models/ood_calibration.json`). Ada unit test OOD (`tests/test_ood.py`), tidak ada evaluasi open-set penyakit tak dikenal. Multifoto = stabilitas/agreement, bukan open-set recognition.

## 6. Temuan D - Kelayakan Menambah Penyakit Baru (PENDAPAT)

| Penyakit | Gejala terlihat di foto daun? | Risiko mirip existing | Dataset publik terverifikasi | Rekomendasi |
|---|---|---|---|---|
| #4 Gosong palsu (false smut) | Tidak utama; gejala khas di malai/bulir | Rendah vs kelas daun, tapi salah domain objek | Belum diverifikasi | Tunda/edukasi; bukan prioritas foto daun |
| #5 Busuk batang (stem rot) | Sebagian; utama di batang/pelepah bawah | Bisa mirip Sheath Blight (label 3) | Belum diverifikasi | Tunda; butuh definisi cakupan pelepah/batang |
| #7 Bercak garis bakteri (bacterial leaf streak) | Ya, gejala daun | Tinggi dengan BLB (label 1) | Belum diverifikasi | Kandidat bila ada data berlabel tepercaya + evaluasi pemisahan vs BLB |
| #9 Kerdil rumput (grassy stunt) | Sebagian; habitus tanaman utuh penting | Bisa mirip tungro/stres hara | Belum diverifikasi | Tunda/edukasi; foto daun tunggal mungkin tidak cukup |
| #10 Kerdil hampa (ragged stunt) | Sebagian; habitus tanaman utuh penting | Bisa mirip #9/tungro/stres | Belum diverifikasi | Tunda/edukasi |

## 7. Temuan E - Ketidakkonsistenan

1. Acuan meminta 10 penyakit; implementasi aktual 7 kelas model (6 penyakit + sehat). (`models/class_names.json`, `ml/config.py`)
2. README/TODO/REQUIREMENTS menyatakan 8 label target (0-7, label 6 OOD status) — konsisten dengan kode, tidak dengan daftar acuan 10 penyakit.
3. Label 5 NBS ada di sistem tapi bukan bagian 10 acuan; rawan disalahartikan sebagai Bercak garis bakteri.
4. Footer UI "Sistem Identifikasi Penyakit Blas Padi" (`core/templates/core/base.html:49`) vs cakupan multi-penyakit aktual.
5. Nama UI "Blas (daun)" (`core/views.py:116`) vs "Blas (Leaf Blast)" (model/DB).
6. `requirements.txt`/`REQUIREMENTS.txt` tidak ada di root saat audit; README merujuk `requirements.txt`.

## 8. TIDAK TERBUKTI

1. Perilaku model pada gambar nyata penyakit #4,#5,#7,#9,#10 (tidak ada gambar contoh).
2. OOD mampu menangkap 5 penyakit tersebut (tidak ada evaluasi OOD open-set untuk penyakit itu).
3. Ketersediaan/lisensi dataset publik untuk 5 penyakit tersebut (tidak diverifikasi eksternal).
4. Nama ilmiah patogen lengkap (tidak tertulis di repo/DB).
5. Kesesuaian konten penyakit oleh pakar (semua draft, sumber "perlu dicek").
6. Maksud pemilik proyek menyamakan NBS dengan Bercak garis bakteri (tidak ada bukti; bertentangan dengan nama/penyebab).
7. Klaim performa lapangan Lombok/Indonesia (tidak ada data/evaluasi lokal).
8. Isi PDF resmi Savar (disebut tidak terbaca di `reports/audit_savar.md`).

## 9. Rekomendasi Bertahap

1. (Murah) Klarifikasi ruang lingkup resmi: sistem saat ini mendukung 6 penyakit daun/padi + sehat, bukan 10 penyakit acuan. Tulis eksplisit di UI/README.
2. (Murah) Perbaiki copy UI: bedakan NBS vs Bercak garis bakteri; ganti footer "Penyakit Blas Padi" ke "Penyakit Daun Padi".
3. (Murah) Tambah disclaimer "penyakit di luar 6 kelas dapat salah terklasifikasi" pada hasil tidak yakin/umum.
4. (Sedang) Kumpulkan set uji gambar #4,#5,#7,#9,#10 untuk evaluasi false-positive/forced prediction; jangan latih dulu.
5. (Sedang) Jika ekspansi, prioritaskan penyakit bergejala daun jelas: #7 Bercak garis bakteri setelah data terverifikasi; pertimbangkan #5 busuk batang hanya bila cakupan pelepah/batang didefinisikan.
6. (Mahal) Penambahan kelas baru butuh: data berlabel+lisensi, update mapping/manifest/split, retrain+eval, update class_names/model/DB/UI/tests, review pakar.
