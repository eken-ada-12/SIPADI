# Evaluasi Model (test)

- Model: `models\v2\seed44_best.pth`
- Split: test (n=73)
- Accuracy: 0.7534 (95% bootstrap CI 0.6438-0.8493)
- Macro F1: 0.7625 (95% bootstrap CI 0.6526-0.8492)
- Weighted F1: 0.7646
- Threshold terkalibrasi (val): 0.5

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 1.0000 | 0.7000 | 0.8235 | 10 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.7143 | 0.9091 | 0.8000 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 1.0000 | 0.8000 | 0.8889 | 10 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 1.0000 | 0.8182 | 0.9000 | 11 |
| 4 | 4 | Tungro | 0.8750 | 0.6364 | 0.7368 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.4615 | 0.6000 | 0.5217 | 10 |
| 6 | 7 | Blas (Leaf Blast) | 0.5714 | 0.8000 | 0.6667 | 10 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=2/10, b->a=0/10
- 1<->3: a->b=0/11, b->a=0/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\v2\training\seed44\confusion_matrix_test.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\v2\training\seed44\confusion_matrix_test.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\v2\training\seed44\misclassified_test.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\v2\training\seed44\per_class_metrics_test.csv`