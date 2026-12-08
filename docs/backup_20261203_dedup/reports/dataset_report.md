# Laporan Dataset SIPADI

- Mode: DRY-RUN (tidak menyalin)
- Seed: 42
- TOTAL_SAMPLES target: 500
- include_augmented: False
- allow_empty_labels: False
- imagehash tersedia: True
- File kandidat mapping: 6633; bersih: 6251; terpilih: 500; ditolak: 382

## Alokasi per label

| Label | Nama | Tersedia bersih | Target skenario A (sekarang) | Terpilih | Train | Val | Test | Target skenario B (ideal 8 kelas) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | Padi sehat | 1753 | 71 | 71 | 50 | 11 | 10 | 62 |
| 1 | Hawar daun bakteri | 587 | 72 | 72 | 50 | 11 | 11 | 62 |
| 2 | Bercak cokelat | 347 | 71 | 71 | 50 | 11 | 10 | 62 |
| 3 | Hawar pelepah | 600 | 72 | 72 | 50 | 11 | 11 | 63 |
| 4 | Tungro | 1210 | 72 | 72 | 50 | 11 | 11 | 63 |
| 5 | Bercak cokelat sempit | 465 | 71 | 71 | 50 | 11 | 10 | 62 |
| 6 | Gambar tidak sesuai / gejala tidak dikenali | 0 | 0 | 0 | 0 | 0 | 0 | 63 |
| 7 | Blas | 1289 | 71 | 71 | 50 | 11 | 10 | 63 |

## Komposisi sumber per label (terpilih)

- Label 0: Rice Leaf and Crop Disease Detection Dataset (Mendeley)=23, RiceLeafBD Sylhet (Mendeley)=24, RiceLeafBD Savar (Mendeley)=24
- Label 1: Rice Leaf and Crop Disease Detection Dataset (Mendeley)=22, RiceLeafBD Sylhet (Mendeley)=50
- Label 2: RiceLeafBD Sylhet (Mendeley)=71
- Label 3: RiceLeafBD Savar (Mendeley)=72
- Label 4: Rice Leaf and Crop Disease Detection Dataset (Mendeley)=24, RiceLeafBD Sylhet (Mendeley)=24, RiceLeafBD Savar (Mendeley)=24
- Label 5: RiceLeafBD Savar (Mendeley)=71
- Label 6: DITUNDA (--exclude-labels)
- Label 7: Rice Leaf and Crop Disease Detection Dataset (Mendeley)=35, RiceLeafBD Savar (Mendeley)=36

## Tabel kelas x sumber (terpilih)

| Label | Rice Leaf and Crop Disease Detection Dataset (Mendeley) | RiceLeafBD Savar (Mendeley) | RiceLeafBD Sylhet (Mendeley) | Total |
|---:|---:|---:|---:|---:|
| 0 | 23 | 24 | 24 | 71 |
| 1 | 22 | 0 | 50 | 72 |
| 2 | 0 | 0 | 71 | 71 |
| 3 | 0 | 72 | 0 | 72 |
| 4 | 24 | 24 | 24 | 72 |
| 5 | 0 | 71 | 0 | 71 |
| 6 | 0 | 0 | 0 | 0 |
| 7 | 35 | 36 | 0 | 71 |

## Peringatan dominasi sumber

- Label 2 hanya punya 1 sumber: {'mendeley_kx9rx8p2mz1': 71}
- Label 2 didominasi sumber mendeley_kx9rx8p2mz1: 71/71 (100%)
- Label 3 hanya punya 1 sumber: {'mendeley_sjkptpgv79': 72}
- Label 3 didominasi sumber mendeley_sjkptpgv79: 72/72 (100%)
- Label 5 hanya punya 1 sumber: {'mendeley_sjkptpgv79': 71}
- Label 5 didominasi sumber mendeley_sjkptpgv79: 71/71 (100%)

## Analisis nama file Savar (laporan, tanpa kesimpulan otomatis)

### Label 3 - data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight (total 626)
| Pola | Jumlah |
|---|---:|
| long_number+trailing_number | 619 |
| aug_keyword+long_number | 4 |
| aug_keyword+long_number+paren_number | 2 |
| long_number | 1 |
- Kelompok nama dasar dengan >1 varian: 4
  - base `img_20241029`: 561 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_113349.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_113818.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_113920.jpg
  - base `img_20241031`: 40 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241031_123618.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241031_123626.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241031_123638.jpg
  - base `pxl_20241029`: 6 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115947625.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115950127.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115952938.jpg
  - base `img_20241029_124634 - copy`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_124634 - Copy (2).jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_124634 - Copy (3).jpg

### Label 5 - data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot (total 476)
| Pola | Jumlah |
|---|---:|
| long_number+trailing_number | 476 |
- Kelompok nama dasar dengan >1 varian: 2
  - base `img_20241031`: 443 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123820.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123822.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123900.jpg
  - base `img_20241031_130258`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130258_1.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130258_2.jpg

### Label 0 - data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf (total 834)
| Pola | Jumlah |
|---|---:|
| long_number+trailing_number | 656 |
| long_number | 178 |
- Kelompok nama dasar dengan >1 varian: 32
  - base `img_20241031`: 542 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_132440.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_132441.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_132450.jpg
  - base `img_20241103`: 16 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241103_124632.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241103_124634.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241103_124637.jpg
  - base `img20241103125234`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG20241103125234.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG20241103125234_01.jpg
  - base `img20241103125252`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG20241103125252.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG20241103125252_01.jpg
  - base `img20241103125326`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG20241103125326.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG20241103125326_01.jpg

### Label 4 - data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro (total 494)
| Pola | Jumlah |
|---|---:|
| long_number+trailing_number | 327 |
| long_number | 167 |
- Kelompok nama dasar dengan >1 varian: 8
  - base `img_20241103`: 312 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG_20241103_103838.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG_20241103_103839.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG_20241103_103842.jpg
  - base `img20241103112503`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103112503.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103112503_01.jpg
  - base `img20241103113159`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113159.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113159_01.jpg
  - base `img20241103113203`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113203.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113203_01.jpg
  - base `img20241103113212`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113212.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113212_01.jpg

### Label 7 - data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast (total 720)
| Pola | Jumlah |
|---|---:|
| long_number+trailing_number | 516 |
| long_number | 204 |
- Kelompok nama dasar dengan >1 varian: 24
  - base `img_20241103`: 439 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_120527.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_120530.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_120537.jpg
  - base `img20241103120555`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120555.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120555_01.jpg
  - base `img20241103120624`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120624.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120624_01.jpg
  - base `img20241103120640`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120640.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120640_01.jpg
  - base `img20241103120758`: 2 file, contoh: data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120758.jpg; data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103120758_01.jpg

## Near-duplicate dalam label (phash jarak <= ambang, laporan saja)

- Ambang: 10
| Label | Total bersih | Kelompok near-dup | Overlap sumber dalam kelompok |
|---:|---:|---:|---|
| 0 | 1753 | 316 | {'mendeley_g7tcwvshff1': 98, 'mendeley_sjkptpgv79': 219, 'mendeley_kx9rx8p2mz1': 2} |
| 1 | 587 | 45 | {'mendeley_g7tcwvshff1': 35, 'mendeley_kx9rx8p2mz1': 10} |
| 4 | 1210 | 145 | {'mendeley_g7tcwvshff1': 16, 'mendeley_kx9rx8p2mz1': 8, 'mendeley_sjkptpgv79': 121} |
| 7 | 1289 | 240 | {'mendeley_g7tcwvshff1': 23, 'mendeley_sjkptpgv79': 217} |
| 2 | 347 | 6 | {'mendeley_kx9rx8p2mz1': 6} |
| 3 | 600 | 61 | {'mendeley_sjkptpgv79': 61} |
| 5 | 465 | 108 | {'mendeley_sjkptpgv79': 108} |

- Contoh label 0:
  - size=5 sources={'mendeley_g7tcwvshff1': 5} paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_143711.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_150607.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_150622.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_150701.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_150705.jpg
  - size=6 sources={'mendeley_g7tcwvshff1': 6} paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144133.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_155019.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_155020.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_155021.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_155022.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_155023.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144151.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145141.jpg
  - size=4 sources={'mendeley_g7tcwvshff1': 2, 'mendeley_sjkptpgv79': 2} paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144221.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_151740.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_134651.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_134652.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144657.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144701.jpg
- Contoh label 1:
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_155611.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155614.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_155935.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155941.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_155954.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155956.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_160010.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160013.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_160018.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160019.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160020.jpg
- Contoh label 2:
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} paths=data-gambar/Brown Spot/310062871_1876024519400996_8219913860789849669_n.jpg | data-gambar/Brown Spot/313512745_1168304934102850_7313338003394803090_n.jpg
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} paths=data-gambar/Brown Spot/310885383_815755239635944_8200766767589677304_n.jpg | data-gambar/Brown Spot/311380503_1351490178930581_846371559059730686_n.jpg
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} paths=data-gambar/Brown Spot/311216422_438794945077183_6633890714686824563_n.jpg | data-gambar/Brown Spot/313021143_670068854703164_5946638557118877665_n.jpg
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} paths=data-gambar/Brown Spot/312326382_3211361932446366_6682615499917169209_n.jpg | data-gambar/Brown Spot/313843566_448312090764650_153050250218982431_n.jpg
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} paths=data-gambar/Brown Spot/312503446_540164490875263_2001101002353738981_n.jpg | data-gambar/Brown Spot/313497222_1182350742356260_5290045930983092519_n.jpg
- Contoh label 3:
  - size=4 sources={'mendeley_sjkptpgv79': 4} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114157.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114202.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114205.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114212.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114313.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114316.jpg
  - size=4 sources={'mendeley_sjkptpgv79': 4} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114321.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114325.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114327.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114331.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114407.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114409.jpg
  - size=3 sources={'mendeley_sjkptpgv79': 3} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_120233.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_120236.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_120239.jpg
- Contoh label 4:
  - size=3 sources={'mendeley_g7tcwvshff1': 3} paths=data-gambar/Tungro/orginal/20241114_152021.jpg | data-gambar/Tungro/orginal/20241114_152024.jpg | data-gambar/Tungro/orginal/20241114_152025.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} paths=data-gambar/Tungro/orginal/20241114_152033.jpg | data-gambar/Tungro/orginal/20241114_152035.jpg | data-gambar/Tungro/orginal/20241114_152037.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} paths=data-gambar/Tungro/orginal/20241114_152034.jpg | data-gambar/Tungro/orginal/20241114_152038.jpg | data-gambar/Tungro/orginal/20241114_152039.jpg
  - size=5 sources={'mendeley_g7tcwvshff1': 5} paths=data-gambar/Tungro/orginal/20241114_154220.jpg | data-gambar/Tungro/orginal/20241114_154221.jpg | data-gambar/Tungro/orginal/20241114_154222.jpg | data-gambar/Tungro/orginal/20241114_154223.jpg | data-gambar/Tungro/orginal/20241114_154224.jpg
  - size=6 sources={'mendeley_g7tcwvshff1': 6} paths=data-gambar/Tungro/orginal/20241114_154225.jpg | data-gambar/Tungro/orginal/20241114_154226.jpg | data-gambar/Tungro/orginal/20241114_154227.jpg | data-gambar/Tungro/orginal/20241114_154228.jpg | data-gambar/Tungro/orginal/20241114_154229.jpg | data-gambar/Tungro/orginal/20241114_154231.jpg
- Contoh label 5:
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123820.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123822.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124013.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124015.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124052.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124054.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124100.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124101.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124327.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124328.jpg
- Contoh label 7:
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_112212.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_122144.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_120744.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_123157.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_122333.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_124307.jpg
  - size=23 sources={'mendeley_g7tcwvshff1': 23} paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_122620.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_144227.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_144304.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_144525.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_145456.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_150527.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_151431.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241114_151906.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_150158.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_153425.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_154109.jpg

## Pemeriksaan kebocoran lintas split (phash jarak <= ambang)

- PERINGATAN KERAS: 7 pasangan lintas split terdeteksi. Penyalinan harus dihentikan.
  - label 0 dist=10 test:data-gambar/Healthy _leaf/orginal/leaf/20241114_153641.jpg <-> train:data-gambar/Healthy _leaf/orginal/leaf/20241114_144815.jpg
  - label 3 dist=4 test:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_130627.jpg <-> train:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_130625.jpg
  - label 5 dist=10 test:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124344.jpg <-> train:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124600.jpg
  - label 5 dist=6 train:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130024_1.jpg <-> test:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130026.jpg
  - label 5 dist=4 test:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130026.jpg <-> train:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130025.jpg
  - label 5 dist=6 train:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130805.jpg <-> test:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130803.jpg
  - label 5 dist=2 val:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130448.jpg <-> test:data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_130450.jpg

## Duplikat lintas label

Kebijakan: jika hash sama muncul di >1 label, gambar dihapus dari SEMUA label. Duplikat dalam satu label: pertahankan satu.

| Pasangan label | Jumlah kejadian hash lintas label |
|---|---:|
| 0 - 4 | 59 |
| 0 - 5 | 1 |
| 1 - 2 | 3 |
| 1 - 4 | 18 |
| 2 - 4 | 1 |

| Label | Dihapus karena lintas label | Tersedia bersih setelah dedup |
|---:|---:|---:|
| 0 | 60 | 1753 |
| 1 | 21 | 587 |
| 2 | 4 | 347 |
| 3 | 0 | 600 |
| 4 | 78 | 1210 |
| 5 | 1 | 465 |
| 6 | 0 | 0 |
| 7 | 0 | 1289 |

Detail: `reports/cross_label_duplicates.csv` (164 baris).

## Statistik Mapping (sebelum dedup)

| Path | Label | Status | Type | Direct | Recursive | Kandidat sebelum dedup |
|---|---:|---|---|---:|---:|---:|
| data-gambar/Healthy _leaf/orginal | 0 | APPROVED_CANDIDATE | original | 0 | 771 | 771 |
| data-gambar/Bacterial Leaf Blight/orginal | 1 | APPROVED_CANDIDATE | original | 262 | 262 | 262 |
| data-gambar/Tungro/orginal | 4 | APPROVED_CANDIDATE | original | 298 | 298 | 298 |
| data-gambar/Rice Blast/orginal | 7 | APPROVED_CANDIDATE | original | 0 | 592 | 592 |
| data-gambar/Healthy _leaf/aug | 0 | EXCLUDE | augmented | 601 | 601 | 0 |
| data-gambar/Bacterial Leaf Blight/augmented | 1 | EXCLUDE | augmented | 0 | 716 | 0 |
| data-gambar/Tungro/augmented | 4 | EXCLUDE | augmented | 0 | 3447 | 0 |
| data-gambar/Rice Blast/augmented | 7 | EXCLUDE | augmented | 0 | 2751 | 0 |
| data-gambar/Healthy Leaf | 0 | APPROVED_CANDIDATE | original | 252 | 252 | 252 |
| data-gambar/RiceLeafBD_Sylhet/Bacterial Leaf Blight | 1 | APPROVED_CANDIDATE | original | 422 | 422 | 422 |
| data-gambar/Brown Spot | 2 | APPROVED_CANDIDATE | original | 356 | 356 | 356 |
| data-gambar/Tungro Virus | 4 | APPROVED_CANDIDATE | original | 530 | 530 | 530 |
| data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight | 3 | APPROVED_CANDIDATE | original | 626 | 626 | 626 |
| data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot | 5 | APPROVED_CANDIDATE | original | 476 | 476 | 476 |
| data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf | 0 | APPROVED_CANDIDATE | original | 834 | 834 | 834 |
| data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro | 4 | APPROVED_CANDIDATE | original | 494 | 494 | 494 |
| data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast | 7 | APPROVED_CANDIDATE | original | 720 | 720 | 720 |
| data-gambar/Rice/orginal | TBD | TBD | original | 0 | 585 | 0 |
| data-gambar/Rice/augmented | TBD | TBD | augmented | 0 | 743 | 0 |
| bukan penyakit blas | TBD | TBD | unknown | 0 | 0 | 0 |
| batang sehat | EXCLUDE | EXCLUDE | out_of_scope | 0 | 0 | 0 |
| batang mulai sehat | EXCLUDE | EXCLUDE | out_of_scope | 0 | 0 | 0 |
| batan mulai amblas | EXCLUDE | EXCLUDE | out_of_scope | 0 | 0 | 0 |
| daun sehat | TBD | TBD | original | 0 | 0 | 0 |
| daun amblas | TBD | TBD | original | 0 | 0 | 0 |
| daun gejala blas | TBD | TBD | original | 0 | 0 | 0 |

## Peringatan

- TBD dilewati: data-gambar/Rice/orginal (data-gambar/Rice (sumber TBD))
- TBD dilewati: data-gambar/Rice/augmented (data-gambar/Rice (sumber TBD))
- TBD dilewati: bukan penyakit blas (Dataset lama 6 folder (lokasi akan dikonfirmasi pengguna))
- TBD dilewati: daun sehat (Dataset lama 6 folder (lokasi akan dikonfirmasi pengguna))
- TBD dilewati: daun amblas (Dataset lama 6 folder (lokasi akan dikonfirmasi pengguna))
- TBD dilewati: daun gejala blas (Dataset lama 6 folder (lokasi akan dikonfirmasi pengguna))
- Label ditunda via --exclude-labels: [6]. Label ditunda tidak dihitung dalam target; total 500 dibagi ke label aktif (sesuai point 5). Kuota label KOSONG tetap tidak dibagikan.
- PERINGATAN KERAS: 7 pasangan near-duplicate lintas split terdeteksi (jarak phash <= 10). Penyalinan HARUS dihentikan.
- Label 6 DITUNDA oleh --exclude-labels: tidak dihitung sebagai kosong operasional; kuota tidak dibagikan.
- Data uji sangat kecil (sekitar 9 gambar per label pada kondisi ideal) sehingga evaluasi model nanti bersifat awal dan tidak stabil.
- imagehash terpasang: dedup MD5 + perceptual hash (phash) aktif.

## Alasan penolakan

- cross_label_duplicate_md5: 162
- duplicate_phash_within_label_of: 124
- duplicate_md5_within_label_of: 94
- cross_label_duplicate_phash: 2

## Sumber dan lisensi

| Sumber | URL/DOI | Lisensi | Catatan |
|---|---|---|---|
| Rice Leaf and Crop Disease Detection Dataset (Mendeley) | 10.17632/g7tcwvshff.1 | TBD | Jumlah file asli identik dengan folder orginal di data-gambar; verifikasi lisensi manual wajib sebelum penggunaan/publikasi. |
| RiceLeafBD Sylhet (Mendeley) | 10.17632/kx9rx8p2mz.1 | TBD | Lisensi belum dicek manual oleh pengguna; jangan dianggap izin penggunaan. Dataset diekstrak manual ke data-gambar/. |
| RiceLeafBD Savar (Mendeley) | 10.17632/sjkptpgv79.1 | TBD | Lisensi TBD (belum dicek manual). Folder RiceLeafBD_Savar dipetakan ke label 3,5,0,4,7 (original only). |
| data-gambar/Rice (sumber TBD) | TBD | TBD | Jangan dipetakan sebelum verifikasi visual manual. Dugaan: kelas Rice umum, bukan penyakit spesifik. |
| Dataset lama 6 folder (lokasi akan dikonfirmasi pengguna) | TBD | TBD | Folder lama belum ditemukan di workspace saat inventarisasi; jangan dianggap hilang. Mapping disiapkan sebagai TBD/EXCLUDE. |
