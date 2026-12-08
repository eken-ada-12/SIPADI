# Analisis Kesalahan Klasifikasi (test, dataset_v2)

Sumber: `misclassified_test.csv` tiap seed. Total salah klasifikasi per seed:

- seed 42: 13 dari 73 gambar
- seed 43: 14 dari 73 gambar
- seed 44: 18 dari 73 gambar

## Pasangan kelas paling sering tertukar (agregat 3 seed)

| Peringkat | Aktual -> Prediksi | Jumlah |
|---:|---|---:|
| 1 | 4-Tungro -> 1-Hawar daun bakteri (Bacterial Leaf Blight) | 9 |
| 2 | 7-Blas (Leaf Blast) -> 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) | 5 |
| 3 | 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) -> 7-Blas (Leaf Blast) | 4 |
| 4 | 4-Tungro -> 7-Blas (Leaf Blast) | 2 |
| 5 | 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) -> 3-Hawar pelepah (Sheath Blight) | 2 |
| 6 | 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) -> 0-Padi sehat | 2 |
| 7 | 7-Blas (Leaf Blast) -> 0-Padi sehat | 2 |
| 8 | 0-Padi sehat -> 7-Blas (Leaf Blast) | 2 |
| 9 | 1-Hawar daun bakteri (Bacterial Leaf Blight) -> 4-Tungro | 2 |
| 10 | 0-Padi sehat -> 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) | 2 |

## Contoh: 4-Tungro -> 1-Hawar daun bakteri (Bacterial Leaf Blight) (total 9)

| # | Seed | Path | Confidence |
|---:|---:|---|---:|
| 1 | 42 | `D:\workshop\SIPADI\dataset_v2\test\4\309926485_661575525361211_8667938868942051720_n__557ec1b7a0.jpg` | 0.9387 |
| 2 | 42 | `D:\workshop\SIPADI\dataset_v2\test\4\314437223_675004010809155_2113406423094481702_n__bdb65101a0.jpg` | 0.3259 |
| 3 | 43 | `D:\workshop\SIPADI\dataset_v2\test\4\309926485_661575525361211_8667938868942051720_n__557ec1b7a0.jpg` | 0.9191 |
| 4 | 43 | `D:\workshop\SIPADI\dataset_v2\test\4\314392161_1892003577811837_4999010892914295676_n__69e5ca47ec.jpg` | 0.7167 |
| 5 | 43 | `D:\workshop\SIPADI\dataset_v2\test\4\314437223_675004010809155_2113406423094481702_n__bdb65101a0.jpg` | 0.5504 |
| 6 | 43 | `D:\workshop\SIPADI\dataset_v2\test\4\314466146_1066596810682934_1186717844039819600_n (1)__93600d7df4.jpg` | 0.3964 |
| 7 | 44 | `D:\workshop\SIPADI\dataset_v2\test\4\309926485_661575525361211_8667938868942051720_n__557ec1b7a0.jpg` | 0.9207 |
| 8 | 44 | `D:\workshop\SIPADI\dataset_v2\test\4\310227896_861699958363810_4646590070449898376_n__f7d1b92698.jpg` | 0.4977 |
| 9 | 44 | `D:\workshop\SIPADI\dataset_v2\test\4\314466146_1066596810682934_1186717844039819600_n (1)__93600d7df4.jpg` | 0.5108 |

## Contoh: 7-Blas (Leaf Blast) -> 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) (total 5)

| # | Seed | Path | Confidence |
|---:|---:|---|---:|
| 1 | 42 | `D:\workshop\SIPADI\dataset_v2\test\7\IMG_20241103_123007__62822945b4.jpg` | 0.7943 |
| 2 | 42 | `D:\workshop\SIPADI\dataset_v2\test\7\IMG_20241114_154946__43b489da0a.jpg` | 0.3693 |
| 3 | 43 | `D:\workshop\SIPADI\dataset_v2\test\7\IMG_20241103_123007__62822945b4.jpg` | 0.7710 |
| 4 | 44 | `D:\workshop\SIPADI\dataset_v2\test\7\IMG_20241103_120606__e9c9ceaa0d.jpg` | 0.3425 |
| 5 | 44 | `D:\workshop\SIPADI\dataset_v2\test\7\IMG_20241103_123007__62822945b4.jpg` | 0.8898 |

## Contoh: 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) -> 7-Blas (Leaf Blast) (total 4)

| # | Seed | Path | Confidence |
|---:|---:|---|---:|
| 1 | 43 | `D:\workshop\SIPADI\dataset_v2\test\5\IMG_20241031_125702__5de290495f.jpg` | 0.5549 |
| 2 | 44 | `D:\workshop\SIPADI\dataset_v2\test\5\IMG_20241031_123938__e71a33bcff.jpg` | 0.5852 |
| 3 | 44 | `D:\workshop\SIPADI\dataset_v2\test\5\IMG_20241031_125702__5de290495f.jpg` | 0.2832 |
| 4 | 44 | `D:\workshop\SIPADI\dataset_v2\test\5\IMG_20241031_132517__d849002042.jpg` | 0.4065 |

## Contoh: 4-Tungro -> 7-Blas (Leaf Blast) (total 2)

| # | Seed | Path | Confidence |
|---:|---:|---|---:|
| 1 | 42 | `D:\workshop\SIPADI\dataset_v2\test\4\IMG_20241103_111404_1__d2d82c5e0b.jpg` | 0.4867 |
| 2 | 44 | `D:\workshop\SIPADI\dataset_v2\test\4\IMG_20241103_111404_1__d2d82c5e0b.jpg` | 0.3736 |

## Contoh: 5-Bercak cokelat sempit (Narrow Brown Leaf Spot) -> 3-Hawar pelepah (Sheath Blight) (total 2)

| # | Seed | Path | Confidence |
|---:|---:|---|---:|
| 1 | 42 | `D:\workshop\SIPADI\dataset_v2\test\5\IMG_20241031_123938__e71a33bcff.jpg` | 0.4970 |
| 2 | 43 | `D:\workshop\SIPADI\dataset_v2\test\5\IMG_20241031_123938__e71a33bcff.jpg` | 0.2858 |
