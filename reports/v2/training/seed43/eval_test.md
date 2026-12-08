# Evaluasi Model (test)

- Model: `models\v2\seed43_best.pth`
- Split: test (n=73)
- Accuracy: 0.8082 (95% bootstrap CI 0.7123-0.8904)
- Macro F1: 0.8102 (95% bootstrap CI 0.7123-0.8867)
- Weighted F1: 0.8086
- Threshold terkalibrasi (val): 0.8

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.8889 | 0.8000 | 0.8421 | 10 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.6667 | 0.9091 | 0.7692 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 1.0000 | 1.0000 | 1.0000 | 10 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 0.9091 | 0.9091 | 0.9091 | 11 |
| 4 | 4 | Tungro | 0.6364 | 0.6364 | 0.6364 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.8750 | 0.7000 | 0.7778 | 10 |
| 6 | 7 | Blas (Leaf Blast) | 0.7778 | 0.7000 | 0.7368 | 10 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=0/10, b->a=0/10
- 1<->3: a->b=0/11, b->a=0/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\v2\training\seed43\confusion_matrix_test.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\v2\training\seed43\confusion_matrix_test.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\v2\training\seed43\misclassified_test.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\v2\training\seed43\per_class_metrics_test.csv`