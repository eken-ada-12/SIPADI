# Evaluasi Model (test)

- Model: `models\seed44_best.pth`
- Split: test (n=73)
- Accuracy: 0.7534 (95% bootstrap CI 0.6575-0.8493)
- Macro F1: 0.7521 (95% bootstrap CI 0.6413-0.8289)
- Weighted F1: 0.7516
- Threshold terkalibrasi (val): 0.6

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 1.0000 | 0.8000 | 0.8889 | 10 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.8000 | 0.7273 | 0.7619 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 0.8333 | 1.0000 | 0.9091 | 10 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.8333 | 0.9091 | 0.8696 | 11 |
| 4 | 4 | Tungro | 0.8333 | 0.4545 | 0.5882 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.6667 | 0.6000 | 0.6316 | 10 |
| 6 | 7 | Blas (Leaf Blast) | 0.5000 | 0.8000 | 0.6154 | 10 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=0/10, b->a=0/10
- 1<->3: a->b=0/11, b->a=0/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\confusion_matrix_test.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\confusion_matrix_test.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\misclassified_test.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\per_class_metrics_test.csv`