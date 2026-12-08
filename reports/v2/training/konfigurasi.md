# Konfigurasi Retraining dataset_v2

Tanggal: 2026-12-03. Tujuan: retraining dan evaluasi ulang **tanpa mengubah aplikasi Django** dan tanpa menimpa artefak lama.

## Lingkup dan jalur

- Data latih/val/test: **hanya** `dataset_v2/{train,val,test}` (500 gambar; train 350, val 77, test 73).
- Artefak baru: `models/v2/` dan `reports/v2/training/`.
- `ml/config.py` **tidak diubah**. Override path dilakukan saat runtime oleh skrip pembungkus:
  - `scripts/retrain_v2.py` -> memanggil `ml/train.py` dengan data/output path v2.
  - `scripts/evaluate_v2.py` -> memanggil `ml/evaluate.py` dengan data/output path v2.
  - `scripts/calibrate_v2.py` -> memanggil `ml.calibrate_ood.calibrate` dengan data/output path v2.
- Model aktif aplikasi tetap `models/best_model.pth`, `models/class_names.json`, `models/ood_calibration.json` (**tidak disentuh**).

## Verifikasi data (prasyarat)

- `reports/v2/integrity_check.md`: **PASS** (500/500 gambar, missing 0, duplikat path 0, MD5 mismatch 0, MD5 lintas split 0, pasangan transform/burst bocor 0).
- Jumlah per label/split:

| Label | Nama | Train | Val | Test | Total |
|---:|---|---:|---:|---:|---:|
| 0 | Padi sehat | 50 | 11 | 10 | 71 |
| 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 50 | 11 | 11 | 72 |
| 2 | Bercak cokelat (Brown Spot) | 50 | 11 | 10 | 71 |
| 3 | Hawar pelepah (Sheath Blight) | 50 | 11 | 11 | 72 |
| 4 | Tungro | 50 | 11 | 11 | 72 |
| 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 50 | 11 | 10 | 71 |
| 7 | Blas (Leaf Blast) | 50 | 11 | 10 | 71 |
| **Total** |  | **350** | **77** | **73** | **500** |

## Hyperparameter (sama dengan training sebelumnya)

| Item | Nilai |
|---|---|
| Backbone | `mobilenet_v3_small` |
| Pretrained | Ya, `MobileNet_V3_Small_Weights.DEFAULT` (cache lokal `mobilenet_v3_small-047dcff4.pth`) |
| Jumlah kelas | 7 (label 0,1,2,3,4,5,7; label 6 ditunda) |
| Image size | 224 x 224 |
| Batch size | 16 |
| Num workers | 0 |
| Seed | 42, 43, 44 (`random`, `numpy`, `torch`, `PYTHONHASHSEED`; cudnn deterministic) |
| Phase 1 | 10 epoch, backbone dibekukan, head classifier dilatih |
| Phase 2 | 20 epoch, 4 blok terakhir `features` + classifier dibuka |
| Optimizer | AdamW |
| LR head | 1e-3 |
| LR backbone | 1e-4 |
| Weight decay | 1e-4 |
| Loss | CrossEntropyLoss dengan `label_smoothing=0.1` |
| Scheduler | ReduceLROnPlateau per phase, `mode="min"` pada val loss, `factor=0.5`, `patience=3` |
| Early stopping | `patience=7` epoch tanpa kenaikan val macro-F1; counter di-reset saat masuk phase 2 |
| Checkpoint | `state_dict` dengan val macro-F1 terbaik (bukan val loss) |
| Mixed precision | Nonaktif |
| Device | CPU (`cuda=False`) |
| Ambang confidence default | 0,70 (fallback; tidak dipakai saat training/evaluasi mentah) |

## Augmentasi

- Train: `RandomResizedCrop(224, scale=(0.8,1.0))`, `RandomHorizontalFlip`, `RandomRotation(15°)`, `ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.02)`, `ToTensor`, `Normalize(mean=(0.485,0.456,0.406), std=(0.229,0.224,0.225))`.
- Val/Test: `Resize((224,224))`, `ToTensor`, `Normalize` dengan mean/std sama di atas.

## Versi library

| Paket | Versi |
|---|---|
| Python | 3.14.4 |
| torch | 2.15.0+cpu |
| torchvision | 0.29.2+cpu |
| numpy | 2.5.5 |
| scikit-learn | 1.9.1 |
| scipy | 1.18.1 |
| Pillow | 13.0.0 |
| matplotlib | 3.11.2 |
| CUDA | tidak tersedia |

Catatan: `scikit-learn` dan `matplotlib` dipasang di lingkungan sebelum evaluasi; tidak ada perubahan pada kode aplikasi maupun `REQUIREMENTS.txt`.

## Perintah yang dijalankan

```
python scripts/retrain_v2.py --seed 42
python scripts/retrain_v2.py --seed 43
python scripts/retrain_v2.py --seed 44
python scripts/evaluate_v2.py --model models/v2/seed{42,43,44}_best.pth --split {val,test} --seed {42,43,44} --out-dir reports/v2/training/seed{42,43,44}
python scripts/summarize_v2.py
python scripts/calibrate_v2.py --model models/v2/best_model.pth --split val --output models/v2/ood_calibration.json
```

## Epoch aktual

| Seed | Epoch dijalankan | Epoch checkpoint terbaik | Val macro-F1 terbaik |
|---:|---:|---:|---:|
| 42 | 19 (early stop) | 12 (phase 2) | 0.6955 |
| 43 | 30 | 24 (phase 2) | 0.7147 |
| 44 | 17 (early stop) | 6 (phase 1) | 0.6751 |

## Artefak yang dihasilkan

- `models/v2/seed42_best.pth`, `models/v2/seed43_best.pth`, `models/v2/seed44_best.pth`
- `models/v2/best_model.pth` (copy dari seed 43, dipilih dari val macro-F1), `models/v2/class_names.json`
- `models/v2/ood_calibration.json`
- `reports/v2/training/train_seed{42,43,44}.csv`
- `reports/v2/training/seed{42,43,44}/{eval_{val,test}.{json,md}, confusion_matrix_{val,test}.{csv,png}, per_class_metrics_{val,test}.csv, misclassified_{val,test}.csv}`
- `reports/v2/training/ringkasan_metrik.md`, `analisis_kesalahan.md`, `selection.json`, `confusion_matrix_test_aggregate.{csv,png}`
