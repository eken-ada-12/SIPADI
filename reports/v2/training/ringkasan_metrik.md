# Ringkasan Metrik Retraining dataset_v2

Model: MobileNetV3-Small, 7 kelas (label 0,1,2,3,4,5,7). Seed 42/43/44.
Metrik dihitung pada checkpoint terbaik tiap seed (dipilih dari val macro-F1).

## VAL

| Seed | Accuracy | Macro-F1 | Macro-Precision | Macro-Recall | Weighted-F1 |
|---:|---:|---:|---:|---:|---:|
| 42 | 0.6883 | 0.6955 | 0.7218 | 0.6883 | 0.6955 |
| 43 | 0.7273 | 0.7147 | 0.7368 | 0.7273 | 0.7147 |
| 44 | 0.6753 | 0.6751 | 0.7252 | 0.6753 | 0.6751 |
| **Mean ± SD** | 0.6970 ± 0.0270 | 0.6951 ± 0.0198 | 0.7279 ± 0.0078 | 0.6970 ± 0.0270 | 0.6951 ± 0.0198 |

### Metrik per kelas VAL (mean ± SD antar seed)

| index | label_id | nama | precision | recall | f1 | support/seed |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.7231 ± 0.0400 | 0.7273 ± 0.1575 | 0.7222 ± 0.0962 | 11 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.7905 ± 0.0082 | 0.9091 ± 0.1575 | 0.8406 ± 0.0682 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.9333 ± 0.1155 | 0.7576 ± 0.0525 | 0.8347 ± 0.0693 | 11 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.8721 ± 0.1371 | 0.6364 ± 0.1575 | 0.7174 ± 0.0879 | 11 |
| 4 | 4 | Tungro | 0.6128 ± 0.1136 | 0.8485 ± 0.1389 | 0.7022 ± 0.0723 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.5217 ± 0.1582 | 0.5455 ± 0.0000 | 0.5247 ± 0.0876 | 11 |
| 6 | 7 | Blas (Leaf Blast) | 0.6421 ± 0.0870 | 0.4545 ± 0.0909 | 0.5239 ± 0.0464 | 11 |

## TEST

| Seed | Accuracy | Macro-F1 | Macro-Precision | Macro-Recall | Weighted-F1 |
|---:|---:|---:|---:|---:|---:|
| 42 | 0.8219 | 0.8127 | 0.8371 | 0.8221 | 0.8129 |
| 43 | 0.8082 | 0.8102 | 0.8220 | 0.8078 | 0.8086 |
| 44 | 0.7534 | 0.7625 | 0.8032 | 0.7519 | 0.7646 |
| **Mean ± SD** | 0.7945 ± 0.0362 | 0.7951 ± 0.0283 | 0.8207 ± 0.0170 | 0.7939 ± 0.0371 | 0.7954 ± 0.0268 |

### Metrik per kelas TEST (mean ± SD antar seed)

| index | label_id | nama | precision | recall | f1 | support/seed |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.8796 ± 0.1253 | 0.8000 ± 0.1000 | 0.8279 ± 0.0126 | 10 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.7381 ± 0.0858 | 0.9091 ± 0.0000 | 0.8129 ± 0.0514 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.9444 ± 0.0962 | 0.9333 ± 0.1155 | 0.9327 ± 0.0592 | 10 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.8983 ± 0.1076 | 0.9091 ± 0.0909 | 0.8964 ± 0.0149 | 11 |
| 4 | 4 | Tungro | 0.8371 ± 0.1848 | 0.6061 ± 0.0525 | 0.6930 ± 0.0515 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.7122 ± 0.2203 | 0.7000 ± 0.1000 | 0.6998 ± 0.1546 | 10 |
| 6 | 7 | Blas (Leaf Blast) | 0.7354 ± 0.1475 | 0.7000 ± 0.1000 | 0.7031 ± 0.0352 | 10 |

## Confusion matrix agregat test (jumlah 3 seed)

Artefak: `confusion_matrix_test_aggregate.csv` dan `.png` di folder ini (nilai = jumlah prediksi 3 seed).
