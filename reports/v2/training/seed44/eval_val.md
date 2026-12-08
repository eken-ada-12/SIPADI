# Evaluasi Model (val)

- Model: `models\v2\seed44_best.pth`
- Split: val (n=77)
- Accuracy: 0.6753 (95% bootstrap CI 0.5841-0.7792)
- Macro F1: 0.6751 (95% bootstrap CI 0.5554-0.7623)
- Weighted F1: 0.6751
- Threshold terkalibrasi (val): 0.5

## Peringatan
- Data uji sangat kecil (10-11 gambar/kelas). Metrik per kelas tidak stabil; interval bootstrap lebar adalah sinyal ketidakpastian, bukan jaminan.
- Threshold confidence bukan detektor gambar non-padi; label 6 ditunda dan tidak dilatih.

## Metrik Per Kelas
| index | label_id | nama | precision | recall | f1 | support |
|---:|---:|---|---:|---:|---:|---:|
| 0 | 0 | Padi sehat | 0.7000 | 0.6364 | 0.6667 | 11 |
| 1 | 1 | Hawar daun bakteri (Bacterial Leaf Blight) | 0.7857 | 1.0000 | 0.8800 | 11 |
| 2 | 2 | Bercak cokelat (Brown Spot) | 1.0000 | 0.7273 | 0.8421 | 11 |
| 3 | 3 | Hawar pelepah (Sheath Blight) | 1.0000 | 0.4545 | 0.6250 | 11 |
| 4 | 4 | Tungro | 0.5000 | 0.8182 | 0.6207 | 11 |
| 5 | 5 | Bercak cokelat sempit (Narrow Brown Leaf Spot) | 0.5455 | 0.5455 | 0.5455 | 11 |
| 6 | 7 | Blas (Leaf Blast) | 0.5455 | 0.5455 | 0.5455 | 11 |

## Analisis Pasangan Rawan Tertukar
- 2<->5: a->b=0/11, b->a=0/11
- 1<->3: a->b=0/11, b->a=0/11

## Artefak
- confusion_matrix_png: `D:\workshop\SIPADI\reports\v2\training\seed44\confusion_matrix_val.png`
- confusion_matrix_csv: `D:\workshop\SIPADI\reports\v2\training\seed44\confusion_matrix_val.csv`
- misclassified_csv: `D:\workshop\SIPADI\reports\v2\training\seed44\misclassified_val.csv`
- per_class_csv: `D:\workshop\SIPADI\reports\v2\training\seed44\per_class_metrics_val.csv`