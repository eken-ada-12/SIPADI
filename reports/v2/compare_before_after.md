# Perbandingan Sebelum vs Sesudah Dedup Transform-Aware + Burst

## Ringkasan

| Metrik | Sebelum (dataset lama) | Sesudah (dry-run v2) |
|---|---:|---:|
| Terpilih total | 500 | 500 |
| Ditolak total | 382 | 422 |
| Grup (algoritma lama identity T=10) | 487 | n/a |
| Grup (transform+burst T=6, dihitung pada seleksi lama) | 451 | n/a |
| Grup (transform+burst T=6, seleksi baru) | n/a | 454 |
| Grup terbesar (transform+burst) | 5 | 4 |
| Pasangan bocor lintas split (transform+burst T=6) | 37 | 0 |

## Terpilih per label dan split

| Label | Sebelum total | Sebelum train/val/test | Sesudah total | Sesudah train/val/test |
|---:|---:|---|---:|---|
| 0 | 71 | 50/11/10 | 71 | 50/11/10 |
| 1 | 72 | 50/11/11 | 72 | 50/11/11 |
| 2 | 71 | 50/11/10 | 71 | 50/11/10 |
| 3 | 72 | 50/11/11 | 72 | 50/11/11 |
| 4 | 72 | 50/11/11 | 72 | 50/11/11 |
| 5 | 71 | 50/11/10 | 71 | 50/11/10 |
| 7 | 71 | 50/11/10 | 71 | 50/11/10 |

## Grup per label (transform+burst T=6)

| Label | Sebelum grup | Sebelum terbesar | Sesudah grup | Sesudah terbesar |
|---:|---:|---:|---:|---:|
| 0 | 66 | 2 | 67 | 2 |
| 1 | 71 | 2 | 71 | 2 |
| 2 | 71 | 1 | 71 | 1 |
| 3 | 66 | 4 | 66 | 2 |
| 4 | 67 | 3 | 67 | 2 |
| 5 | 50 | 4 | 48 | 4 |
| 7 | 60 | 5 | 64 | 3 |

## Alasan penolakan

| Alasan | Sebelum | Sesudah |
|---|---:|---:|
| cross_label_duplicate_md5 | 162 | 162 |
| cross_label_duplicate_phash | 2 | 0 |
| cross_label_phash_transform | 0 | 40 |
| duplicate_md5_within_label_of | 94 | 94 |
| duplicate_phash_within_label_of | 124 | 126 |

## Kebocoran lama yang ditemukan oleh metode baru

- label 0 burst_session d=30 train:`data-gambar/Healthy _leaf/orginal/leaf/20241114_150748.jpg` <-> val:`data-gambar/Healthy _leaf/orginal/leaf/20241114_150755.jpg`
- label 0 burst_session d=26 train:`data-gambar/Healthy _leaf/orginal/leaf/20241114_154128.jpg` <-> val:`data-gambar/Healthy _leaf/orginal/leaf/20241114_154135.jpg`
- label 0 burst_session d=22 test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_141306_1.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Normal_Leaf/IMG_20241031_141313.jpg`
- label 1 burst_session d=26 test:`data-gambar/Bacterial Leaf Blight/orginal/20241114_162055.jpg` <-> train:`data-gambar/Bacterial Leaf Blight/orginal/20241114_162100.jpg`
- label 4 burst_session d=14 train:`data-gambar/Tungro/orginal/IMG_20241114_160430.jpg` <-> test:`data-gambar/Tungro/orginal/IMG_20241114_160439.jpg`
- label 4 burst_session d=22 val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113132.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG_20241103_113139.jpg`
- label 4 burst_session d=18 train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113242.jpg` <-> test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113253.jpg`
- label 4 burst_session d=22 test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG20241103113253.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Tungro/IMG_20241103_113251.jpg`
- label 7 burst_session d=28 val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103121150.jpg` <-> test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121152_1.jpg`
- label 7 burst_session d=26 val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103121150.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121200.jpg`
- label 7 burst_session d=24 val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103121150.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121210.jpg`
- label 7 burst_session d=24 test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121152_1.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121200.jpg`
- label 7 burst_session d=26 test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121152_1.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121210.jpg`
- label 7 burst_session d=18 test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121152_1.jpg` <-> val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121218_1_1.jpg`
- label 7 burst_session d=26 train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121200.jpg` <-> val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121218_1_1.jpg`
- label 7 burst_session d=20 train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121210.jpg` <-> val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121218_1_1.jpg`
- label 7 burst_session d=24 train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103121852.jpg` <-> val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_121847.jpg`
- label 7 burst_session d=24 test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103122105.jpg` <-> train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_122111.jpg`
- label 7 burst_session d=26 val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG20241103123619.jpg` <-> test:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Blast/IMG_20241103_123628_1.jpg`
- label 3 burst_session d=14 train:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_120629.jpg` <-> val:`data-gambar/RiceLeafBD_Savar/RiceLeafBD/Sheath_Blight/IMG_20241029_120740.jpg`

## Kebocoran sesudah

- Tidak ada.

## Definisi

- Sebelum: `dataset/manifest.csv` yang sudah ada.
- Sesudah: `reports/v2/manifest_dryrun.csv` dari dry-run seed 42, 500 sampel, label 6 ditunda; seleksi identik dengan `dataset_v2/manifest.csv` (500 path, diff 0).
- pHash baru memakai praproses audit: grayscale resize 256x256, 8 dihedral transforms.
- Burst: timestamp dari nama file, gap <=10s, span sesi <=120s; digabung dalam label yang sama.
- Cross-label transform threshold=4; near-dup/group threshold=6.
