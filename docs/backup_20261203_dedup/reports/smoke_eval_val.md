# Evaluasi Model (val)

- Model: `models\smoke_best.pth`
- Split: val (n=77)
- Accuracy: 0.1688 (95% bootstrap CI 0.0909-0.2597)
- Macro F1: 0.0785 (95% bootstrap CI 0.0458-0.1133)
- Weighted F1: 0.0785
- Threshold terkalibrasi (val): 0.4

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.1481 | 0.7273 | 0.2462 | 11 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.2273 | 0.4545 | 0.3030 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.0000 | 0.0000 | 0.0000 | 11 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.0000 | 0.0000 | 0.0000 | 11 |
| 4 | 4 | Tungro | 0.0000 | 0.0000 | 0.0000 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.0000 | 0.0000 | 0.0000 | 11 |
| 6 | 7 | Blas (Leaf Blast) | 0.0000 | 0.0000 | 0.0000 | 11 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=0/11, b->a=0/11
- 1<->3: a->b=1/11, b->a=2/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\confusion_matrix_val.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\confusion_matrix_val.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\misclassified_val.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\per_class_metrics_val.csv`