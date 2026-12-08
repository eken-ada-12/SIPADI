# Perbandingan Hasil V2 vs Hasil Lama

## Angka yang dibandingkan

| Sumber | Model | Split | Accuracy | Macro-F1 | Keterangan |
|---|---|---|---:|---:|---|
| Lama | seed43 (`models/seed43_best.pth`) | test | 0.7671 | 0.7556 | Model yang lalu dipakai di aplikasi; lihat `reports/evaluasi_model.md` |
| Lama | rata-rata 3 seed (42/43/44) | test | 0.7443 ± 0.0233 | 0.7350 ± 0.0268 | Angka historis; seed 42=0.7123/0.6972, 43=0.7671/0.7556, 44=0.7534/0.7521 |
| V2 | seed43 (dipilih dari val) | test | 0.8082 | 0.8102 | `models/v2/best_model.pth`; val macro-F1 0.7147 |
| V2 | rata-rata 3 seed (42/43/44) | test | 0.7945 ± 0.0362 | 0.7951 ± 0.0283 | Lihat `ringkasan_metrik.md` |
| V2 | rata-rata 3 seed (42/43/44) | val | 0.6970 ± 0.0270 | 0.6951 ± 0.0198 | Model dipilih berdasarkan val, bukan test |

Selisih angka test (V2 dikurangi lama):

- Model terbaik: accuracy +0.0411, macro-F1 +0.0546.
- Rata-rata 3 seed: accuracy +0.0502, macro-F1 +0.0601 (menggunakan macro-F1 lama 0.7350 ± 0.0268).

## Peringatan penting: angka TIDAK sepenuhnya sebanding

- **Hasil lama dihitung pada dataset dengan 37 grup bocor lintas split** (pasangan burst/near-duplicate yang sama muncul di train/val/test). `reports/v2/compare_before_after.md` mencatat 37 pasangan bocor pada dataset lama dan **0** pada `dataset_v2`.
- **Test set kedua dataset tidak identik.** `dataset_v2` dibangun ulang dengan deduplikasi transform-aware + burst grouping dan group-split baru; 500 gambar tetap dipilih, tetapi anggota train/val/test berubah. Karena itu, perbaikan angka di atas **tidak dapat diartikan sebagai perbaikan bersih sebesar +0.04 sampai +0.06** dan bukan bukti bahwa model v2 secara intrinsik lebih baik.
- Perbandingan yang lebih adil adalah: konfigurasi identik (MobileNetV3-Small, 7 kelas, seed 42/43/44, hyperparameter sama) pada dua versi data yang berbeda; hasilnya menunjukkan model tetap achievable setelah kebocoran dihilangkan, meski val turun ke kisaran 0.68-0.72.
- Ukuran test kecil (73 gambar; 10-11 per kelas). Satu gambar mengubah accuracy ~0.0137; interval bootstrap lebar. Gunakan tren, bukan angka tunggal.

## Interpretasi

- Kebocoran lama cenderung menaikkan skor test lama; setelah dihilangkan, skor val v2 lebih rendah dari val seed43 lama yang tercatat 0.8430 di `reports/evaluasi_model.md`. Namun test v2 justru lebih tinggi dari test lama untuk seed 43 dan rata-rata.
- Seleksi model v2 dilakukan **hanya dari val macro-F1** (seed 43, 0.7147). Test tidak dipakai untuk memilih model; test hanya dilaporkan.
- Model v2 **belum diaktifkan** di Django. `models/best_model.pth`, `models/class_names.json`, dan `models/ood_calibration.json` masih artefak lama.
