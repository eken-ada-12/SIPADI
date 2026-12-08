# Evaluasi Model (test)

- Model: `models\v2\seed42_best.pth`
- Split: test (n=73)
- Accuracy: 0.8219 (95% bootstrap CI 0.7397-0.9041)
- Macro F1: 0.8127 (95% bootstrap CI 0.7088-0.8967)
- Weighted F1: 0.8129
- Threshold terkalibrasi (val): 0.55

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.7500 | 0.9000 | 0.8182 | 10 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.8333 | 0.9091 | 0.8696 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.8333 | 1.0000 | 0.9091 | 10 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.7857 | 1.0000 | 0.8800 | 11 |
| 4 | 4 | Tungro | 1.0000 | 0.5455 | 0.7059 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.8000 | 0.8000 | 0.8000 | 10 |
| 6 | 7 | Blas (Leaf Blast) | 0.8571 | 0.6000 | 0.7059 | 10 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=0/10, b->a=0/10
- 1<->3: a->b=0/11, b->a=0/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\v2\training\seed42\confusion_matrix_test.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\v2\training\seed42\confusion_matrix_test.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\v2\training\seed42\misclassified_test.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\v2\training\seed42\per_class_metrics_test.csv`