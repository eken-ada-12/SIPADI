# Evaluasi Model SIPADI

- Tanggal: 2026-12-02
- Model final: `models/best_model.pth` (dipilih dari seed 43; salinan `models/seed43_best.pth`)
- Test set dievaluasi **satu kali per seed** setelah seleksi model dikunci pada val macro-F1.
- Dataset: 500 gambar terpilih, 7 kelas aktif (0,1,2,3,4,5,7), label 6 ditunda. Split group-split, leakage 0.

## Hasil Lintas 3 Seed (test)

| Seed | Accuracy | Macro F1 | Weighted F1 | 95% CI Acc | 95% CI Macro F1 |
|---:|---:|---:|---:|---|---|
| 42 | 0.7123 | 0.6972 | 0.6948 | [0.6027,0.8082] | [0.5862,0.7827] |
| 43 | 0.7671 | 0.7556 | 0.7567 | [0.6575,0.8630] | [0.6400,0.8426] |
| 44 | 0.7534 | 0.7521 | 0.7516 | [0.6575,0.8493] | [0.6413,0.8289] |

- Mean ± std: Accuracy 0.7443 ± 0.0233; Macro F1 0.7350 ± 0.0268
- Seleksi: spread val macro-F1 across seeds = 0.079 > 0.02, so selected by highest val macro-F1 (seed43=0.8430).

## Metrik Per Kelas (model final seed43, test)

> Peringatan: data test sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; selisih 1-2 gambar mengubah F1 besar.

| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.7000 | 0.7000 | 0.7000 | 10 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.8889 | 0.7273 | 0.8000 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.9091 | 1.0000 | 0.9524 | 10 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.7333 | 1.0000 | 0.8462 | 11 |
| 4 | 4 | Tungro | 0.6667 | 0.7273 | 0.6957 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.8000 | 0.4000 | 0.5333 | 10 |
| 6 | 7 | Blas (Leaf Blast) | 0.7273 | 0.8000 | 0.7619 | 10 |

## Analisis Pasangan Rawan Tertukar (test, seed43)

- 2<->5: a->b=0/10, b->a=0/10
- 1<->3: a->b=0/11, b->a=0/11
- Catatan: pada test set kecil ini tidak ada salah tukar pada 2<->5 dan 1<->3, tetapi ini **tidak** membuktikan model aman; ukuran sampel terlalu kecil.

## Threshold (dikalibrasi di VALIDATION, seed43)

> Threshold bukan detektor gambar non-padi. Label 6 ditunda/tidak dilatih. "Tidak yakin" berarti confidence < threshold.

| threshold | coverage(val) | accuracy(val, diterima) | macro_f1(val, diterima) | n diterima |
|---:|---:|---:|---:|---:|
| 0.30 | 0.9740 | 0.8667 | 0.8646 | 75 |
| 0.35 | 0.9481 | 0.8630 | 0.8630 | 73 |
| 0.40 | 0.9091 | 0.8714 | 0.8710 | 70 |
| 0.45 | 0.8312 | 0.8750 | 0.8694 | 64 |
| 0.50 | 0.7922 | 0.8852 | 0.8813 | 61 |
| 0.55 | 0.7143 | 0.8727 | 0.8721 | 55 |
| 0.60 | 0.7013 | 0.8704 | 0.8701 | 54 |
| 0.65 | 0.6623 | 0.8627 | 0.8582 | 51 |
| 0.70 | 0.5714 | 0.9091 | 0.9029 | 44 |
| 0.75 | 0.5065 | 0.9487 | 0.9462 | 39 |
| 0.80 | 0.4805 | 0.9459 | 0.9380 | 37 |
| 0.85 | 0.4416 | 0.9412 | 0.9280 | 34 |
| 0.90 | 0.3117 | 0.9167 | 0.7937 | 24 |
| 0.95 | 0.1688 | 1.0000 | 1.0000 | 13 |

- Threshold terpilih otomatis (rule: max macro-F1 pada coverage>=0.5): **0.75** (coverage 0.5065, acc 0.9487, macro-F1 0.9462, n=39). Trade-off: akurasi naik tapi ~49% gambar val ditolak sebagai tidak yakin.

## Artefak

- `reports/training_curves.png`, `reports/train_seed42.csv`, `reports/train_seed43.csv`, `reports/train_seed44.csv`
- `reports/confusion_matrix_test.png/.csv`, `reports/per_class_metrics_test.csv`, `reports/misclassified_test.csv`
- `reports/eval_seed42_test.json`, `reports/eval_seed43_test.json`, `reports/eval_seed44_test.json`

## Batasan

- Data kecil (350 train, 77 val, 73 test) dan label 6 tidak dilatih; hasil bukan bukti siap produksi.
- Domain shift mungkin: sumber publik (Bangladesh) vs kondisi lokal Indonesia/Lombok.
- Kelas 2,3,5 sebagian single-source; risiko shortcut dataset.
- CPU-only, 3 seed; belum tuning hyperparameter luas.