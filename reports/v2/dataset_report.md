# Laporan Dataset SIPADI

- Mode: COPY
- Seed: 42
- TOTAL_SAMPLES target: 500
- include_augmented: False
- allow_empty_labels: False
- imagehash tersedia: True
- transform-aware dedup: True (flip H/V + rotasi 90/180/270 + transpose/transverse)
- praproses pHash: grayscale resize 256x256 (sama dengan audit Savar)
- near-dup threshold: 6; cross-label transform threshold: 4
- burst grouping: True; gap=10s; max span=120s
- File kandidat mapping: 6633; bersih: 6211; terpilih: 500; ditolak: 422

## Alokasi per label

| Label | Nama | Tersedia bersih | Target skenario A (sekarang) | Terpilih | Train | Val | Test | Target skenario B (ideal 8 kelas) |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 0 | Padi sehat | 1737 | 71 | 71 | 50 | 11 | 10 | 62 |
| 1 | Hawar daun bakteri | 584 | 72 | 72 | 50 | 11 | 11 | 62 |
| 2 | Bercak cokelat | 347 | 71 | 71 | 50 | 11 | 10 | 62 |
| 3 | Hawar pelepah | 600 | 72 | 72 | 50 | 11 | 11 | 63 |
| 4 | Tungro | 1206 | 72 | 72 | 50 | 11 | 11 | 63 |
| 5 | Bercak cokelat sempit | 455 | 71 | 71 | 50 | 11 | 10 | 62 |
| 6 | Gambar tidak sesuai / gejala tidak dikenali | 0 | 0 | 0 | 0 | 0 | 0 | 63 |
| 7 | Blas | 1282 | 71 | 71 | 50 | 11 | 10 | 63 |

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

- Ambang: 6
| Label | Total bersih | Kelompok near-dup | Overlap sumber dalam kelompok |
|---:|---:|---:|---|
| 0 | 1737 | 139 | {'mendeley_g7tcwvshff1': 26, 'mendeley_sjkptpgv79': 70, 'mendeley_kx9rx8p2mz1': 44} |
| 1 | 584 | 43 | {'mendeley_g7tcwvshff1': 34, 'mendeley_kx9rx8p2mz1': 9} |
| 4 | 1206 | 120 | {'mendeley_g7tcwvshff1': 29, 'mendeley_kx9rx8p2mz1': 38, 'mendeley_sjkptpgv79': 53} |
| 7 | 1282 | 130 | {'mendeley_g7tcwvshff1': 105, 'mendeley_sjkptpgv79': 26} |
| 2 | 347 | 2 | {'mendeley_kx9rx8p2mz1': 2} |
| 3 | 600 | 89 | {'mendeley_sjkptpgv79': 89} |
| 5 | 455 | 65 | {'mendeley_sjkptpgv79': 65} |

- Contoh label 0:
  - size=115 sources={'mendeley_g7tcwvshff1': 115} span=3778s paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_143711.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144221.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145250.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145252.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145254.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145255.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145258.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_145300.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} span=17s paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144102.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144109.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144119.jpg
  - size=6 sources={'mendeley_g7tcwvshff1': 6} span=32s paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144133.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144138.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144147.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144151.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144158.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144205.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=5s paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144309.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144314.jpg
  - size=6 sources={'mendeley_g7tcwvshff1': 6} span=29s paths=data-gambar/Healthy _leaf/orginal/leaf/20241114_144333.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144337.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144341.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144351.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144357.jpg | data-gambar/Healthy _leaf/orginal/leaf/20241114_144402.jpg
- Contoh label 1:
  - size=3 sources={'mendeley_g7tcwvshff1': 3} span=8s paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_155606.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155611.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155614.jpg
  - size=8 sources={'mendeley_g7tcwvshff1': 8} span=34s paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_155922.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155929.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155935.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155941.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155948.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155951.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155954.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_155956.jpg
  - size=12 sources={'mendeley_g7tcwvshff1': 12} span=23s paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_160010.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160013.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160018.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160019.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160020.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160028.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160029.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160030.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} span=18s paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_160100.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160109.jpg | data-gambar/Bacterial Leaf Blight/orginal/20241114_160118.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=6s paths=data-gambar/Bacterial Leaf Blight/orginal/20241114_160130.jpg | data-gambar/Bacterial Leaf Blight/orginal/IMG_20241114_160136.jpg
- Contoh label 2:
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} span=Nones paths=data-gambar/Brown Spot/310062871_1876024519400996_8219913860789849669_n.jpg | data-gambar/Brown Spot/313512745_1168304934102850_7313338003394803090_n.jpg
  - size=2 sources={'mendeley_kx9rx8p2mz1': 2} span=Nones paths=data-gambar/Brown Spot/312326382_3211361932446366_6682615499917169209_n.jpg | data-gambar/Brown Spot/313843566_448312090764650_153050250218982431_n.jpg
- Contoh label 3:
  - size=5 sources={'mendeley_sjkptpgv79': 5} span=15s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114157.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114202.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114204.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114205.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114212.jpg
  - size=8 sources={'mendeley_sjkptpgv79': 8} span=32s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114306.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114313.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114316.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114321.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114325.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114327.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114331.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114338.jpg
  - size=4 sources={'mendeley_sjkptpgv79': 4} span=6s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114404.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114407.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114409.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_114410.jpg
  - size=3 sources={'mendeley_sjkptpgv79': 3} span=6s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_115126.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_115130.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_115132.jpg
  - size=8 sources={'mendeley_sjkptpgv79': 8} span=19s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_115947.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_120003 - Copy.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115947625.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115950127.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115952938.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115956137.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_115958593.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/PXL_20241029_120006530.jpg
- Contoh label 4:
  - size=20 sources={'mendeley_g7tcwvshff1': 20} span=49s paths=data-gambar/Tungro/orginal/20241114_152004.jpg | data-gambar/Tungro/orginal/20241114_152007.jpg | data-gambar/Tungro/orginal/20241114_152010.jpg | data-gambar/Tungro/orginal/20241114_152012.jpg | data-gambar/Tungro/orginal/20241114_152015.jpg | data-gambar/Tungro/orginal/20241114_152016.jpg | data-gambar/Tungro/orginal/20241114_152018.jpg | data-gambar/Tungro/orginal/20241114_152021.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=1s paths=data-gambar/Tungro/orginal/20241114_152106.jpg | data-gambar/Tungro/orginal/20241114_152107.jpg
  - size=12 sources={'mendeley_g7tcwvshff1': 12} span=17s paths=data-gambar/Tungro/orginal/20241114_154220.jpg | data-gambar/Tungro/orginal/20241114_154221.jpg | data-gambar/Tungro/orginal/20241114_154222.jpg | data-gambar/Tungro/orginal/20241114_154223.jpg | data-gambar/Tungro/orginal/20241114_154224.jpg | data-gambar/Tungro/orginal/20241114_154225.jpg | data-gambar/Tungro/orginal/20241114_154226.jpg | data-gambar/Tungro/orginal/20241114_154227.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=10s paths=data-gambar/Tungro/orginal/IMG_20241114_144032.jpg | data-gambar/Tungro/orginal/IMG_20241114_144042.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=9s paths=data-gambar/Tungro/orginal/IMG_20241114_144121.jpg | data-gambar/Tungro/orginal/IMG_20241114_144130.jpg
- Contoh label 5:
  - size=2 sources={'mendeley_sjkptpgv79': 2} span=2s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123820.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123822.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} span=2s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123900.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123902.jpg
  - size=2 sources={'mendeley_sjkptpgv79': 2} span=5s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123938.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_123943.jpg
  - size=4 sources={'mendeley_sjkptpgv79': 4} span=9s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124052.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124054.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124100.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124101.jpg
  - size=7 sources={'mendeley_sjkptpgv79': 7} span=26s paths=data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124324.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124327.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124328.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124335.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124344.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124349.jpg | data-gambar/RiceLeafBD_Savar/RiceLeafBD/Narrow_Brown_Spot/IMG_20241031_124350.jpg
- Contoh label 7:
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=7s paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103351.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103358.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=10s paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103859.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103909.jpg
  - size=3 sources={'mendeley_g7tcwvshff1': 3} span=19s paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103921.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103931.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_103940.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=8s paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_104430.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_104438.jpg
  - size=2 sources={'mendeley_g7tcwvshff1': 2} span=4543s paths=data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_112433.jpg | data-gambar/Rice Blast/orginal/Rice Blast/IMG_20241031_124016.jpg

## Grup hasil transform-aware + burst pada data terpilih

| Label | Terpilih | Grup | Grup terbesar | Grup lintas split |
|---:|---:|---:|---:|---:|
| 0 | 71 | 67 | 2 | 0 |
| 1 | 72 | 71 | 2 | 0 |
| 2 | 71 | 71 | 1 | 0 |
| 3 | 72 | 66 | 2 | 0 |
| 4 | 72 | 67 | 2 | 0 |
| 5 | 71 | 48 | 4 | 0 |
| 7 | 71 | 64 | 3 | 0 |

Detail: `reports/v2/groups.csv`.

## Pemeriksaan kebocoran lintas split (transform-aware + burst)

- Tidak ada pasangan lintas split pada transform-aware <= 6, burst gap 10s/span 120s, atau MD5.

## Duplikat/konflik lintas label

Kebijakan: MD5 sama atau transform-aware pHash <= 4 yang muncul di >1 label dihapus dari SEMUA label. Duplikat persis dalam satu label: pertahankan satu. Near-duplicate/burst dalam satu label tetap dipertahankan tetapi tidak boleh terpecah lintas split.

| Pasangan label | Jumlah kejadian hash lintas label |
|---|---:|
| 0 - 4 | 61 |
| 0 - 5 | 8 |
| 0 - 7 | 7 |
| 1 - 2 | 3 |
| 1 - 4 | 19 |
| 1 - 7 | 1 |
| 2 - 4 | 1 |
| 4 - 5 | 1 |
| 4 - 7 | 2 |
| 5 - 7 | 4 |

| Label | Dihapus karena lintas label | Tersedia bersih setelah dedup |
|---:|---:|---:|
| 0 | 71 | 1737 |
| 1 | 23 | 584 |
| 2 | 4 | 347 |
| 3 | 0 | 600 |
| 4 | 82 | 1206 |
| 5 | 12 | 455 |
| 6 | 0 | 0 |
| 7 | 10 | 1282 |

Detail: `reports/v2/cross_label_duplicates.csv` (202 baris).

Pasangan transform lintas label: `reports/v2/cross_label_transform_pairs.csv` (26 pasangan).
Review manual HTML: `reports/v2/review_konflik.html`.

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
- Label 6 DITUNDA oleh --exclude-labels: tidak dihitung sebagai kosong operasional; kuota tidak dibagikan.
- Data uji sangat kecil (sekitar 9 gambar per label pada kondisi ideal) sehingga evaluasi model nanti bersifat awal dan tidak stabil.
- imagehash terpasang: dedup MD5 + perceptual hash (phash) aktif.

## Alasan penolakan

- cross_label_duplicate_md5: 162
- duplicate_phash_within_label_of: 126
- duplicate_md5_within_label_of: 94
- cross_label_phash_transform: 40

## Sumber dan lisensi

| Sumber | URL/DOI | Lisensi | Catatan |
|---|---|---|---|
| Rice Leaf and Crop Disease Detection Dataset (Mendeley) | 10.17632/g7tcwvshff.1 | TBD | Jumlah file asli identik dengan folder orginal di data-gambar; verifikasi lisensi manual wajib sebelum penggunaan/publikasi. |
| RiceLeafBD Sylhet (Mendeley) | 10.17632/kx9rx8p2mz.1 | TBD | Lisensi belum dicek manual oleh pengguna; jangan dianggap izin penggunaan. Dataset diekstrak manual ke data-gambar/. |
| RiceLeafBD Savar (Mendeley) | 10.17632/sjkptpgv79.1 | TBD | Lisensi TBD (belum dicek manual). Folder RiceLeafBD_Savar dipetakan ke label 3,5,0,4,7 (original only). |
| data-gambar/Rice (sumber TBD) | TBD | TBD | Jangan dipetakan sebelum verifikasi visual manual. Dugaan: kelas Rice umum, bukan penyakit spesifik. |
| Dataset lama 6 folder (lokasi akan dikonfirmasi pengguna) | TBD | TBD | Folder lama belum ditemukan di workspace saat inventarisasi; jangan dianggap hilang. Mapping disiapkan sebagai TBD/EXCLUDE. |
