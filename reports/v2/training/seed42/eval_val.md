# Evaluasi Model (val)

- Model: `models\v2\seed42_best.pth`
- Split: val (n=77)
- Accuracy: 0.6883 (95% bootstrap CI 0.5844-0.7795)
- Macro F1: 0.6955 (95% bootstrap CI 0.5823-0.7792)
- Weighted F1: 0.6955
- Threshold terkalibrasi (val): 0.55

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.7692 | 0.9091 | 0.8333 | 11 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.8000 | 0.7273 | 0.7619 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.8000 | 0.7273 | 0.7619 | 11 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.8889 | 0.7273 | 0.8000 | 11 |
| 4 | 4 | Tungro | 0.7273 | 0.7273 | 0.7273 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.3529 | 0.5455 | 0.4286 | 11 |
| 6 | 7 | Blas (Leaf Blast) | 0.7143 | 0.4545 | 0.5556 | 11 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=2/11, b->a=0/11
- 1<->3: a->b=0/11, b->a=0/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\v2\training\seed42\confusion_matrix_val.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\v2\training\seed42\confusion_matrix_val.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\v2\training\seed42\misclassified_val.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\v2\training\seed42\per_class_metrics_val.csv`