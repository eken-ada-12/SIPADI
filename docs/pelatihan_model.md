# Pelatihan Model SIPADI

## Ringkasan
- Task: klasifikasi gambar daun padi 7 kelas aktif (label 6 ditunda).
- Model: MobileNetV3-Small pretrained ImageNet, head diganti ke 7 output.
- Lingkungan: Python 3.14.4, torch 2.15.0+cpu, torchvision 0.29.2+cpu, CUDA tidak tersedia.
- Data: `dataset/` hasil materialisasi group-split (500 gambar), leakage path/md5/near-dup phash=0, sumber tidak diubah.

## Mapping Label
Label dataset non-kontigu: 0,1,2,3,4,5,7. Model memakai indeks 0..6.
Mapping disimpan di `models/class_names.json`:
- 0->label 0 Padi sehat
- 1->label 1 Hawar daun bakteri
- 2->label 2 Bercak cokelat
- 3->label 3 Hawar pelepah
- 4->label 4 Tungro
- 5->label 5 Bercak cokelat sempit
- 6->label 7 Blas

Unit test: `tests/test_mapping.py` memastikan index 6 == label_id 7.

## Konfigurasi (ml/config.py)
- image_size 224, batch 16, num_workers 0, seed default 42.
- Phase 1: freeze backbone, train head, 10 epoch, lr 1e-3.
- Phase 2: unfreeze 4 block terakhir, 20 epoch, lr head 1e-3 / backbone 1e-4.
- Optimizer AdamW, weight_decay 1e-4.
- Loss CrossEntropyLoss(label_smoothing=0.1), tanpa class weights (data seimbang).
- Scheduler ReduceLROnPlateau(factor 0.5, patience 3), early stopping patience 7.
- Checkpoint terbaik berdasar **val macro-F1**.
- Mixed precision OFF, device CPU.

## Augmentasi
- Train: RandomResizedCrop(224, scale 0.8-1.0), RandomHorizontalFlip, RandomRotation(15), ColorJitter(0.2/0.2/0.2/0.02), ToTensor, Normalize ImageNet.
- Val/Test: Resize(224,224), ToTensor, Normalize ImageNet. Tidak ada augmentasi acak.

## Cara Menjalankan (dari root proyek)
```powershell
# verifikasi mapping
$env:PYTHONPATH='D:\workshop\SIPADI'; .\padi\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v

# smoke test
.\padi\Scripts\python.exe -m ml.train --subset 64 --epochs-phase1 1 --epochs-phase2 1 --batch-size 16 --seed 42 --output-model models/smoke_best.pth --output-log reports/smoke_train_log.csv

# training penuh per seed
.\padi\Scripts\python.exe -m ml.train --seed 42 --output-model models/seed42_best.pth --output-log reports/train_seed42.csv
.\padi\Scripts\python.exe -m ml.train --seed 43 --output-model models/seed43_best.pth --output-log reports/train_seed43.csv
.\padi\Scripts\python.exe -m ml.train --seed 44 --output-model models/seed44_best.pth --output-log reports/train_seed44.csv

# evaluasi (test hanya sekali per seed setelah seleksi dikunci)
.\padi\Scripts\python.exe -m ml.evaluate --model models/seed43_best.pth --split test --bootstrap 1000 --seed 42 --output-md reports/evaluasi_model.md

# prediksi
.\padi\Scripts\python.exe -m ml.predict dataset/test/1/<file>.jpg --model models/best_model.pth --top-k 3
```

## Hasil Aktual
- Smoke test: 1+1 epoch, subset 64, ~3.4-3.5s/epoch, best val macro-F1 0.0785 (sanity check saja).
- Training penuh 3 seed (aktual):
  - seed42: best val macro-F1 0.7927 (epoch 10, phase1), early stop epoch 17.
  - seed43: best val macro-F1 0.8430 (epoch 30, phase2), selesai 30 epoch.
  - seed44: best val macro-F1 0.7640 (epoch 8, phase1), early stop epoch 17.
- Seleksi: spread val macro-F1 0.079 > 0.02 -> pilih seed43 (val macro-F1 tertinggi). `models/best_model.pth` = salinan seed43.
- Test (satu kali per seed, setelah seleksi dikunci):
  - seed42: acc 0.7123, macro-F1 0.6972, 95% CI F1 [0.5862,0.7827]
  - seed43: acc 0.7671, macro-F1 0.7556, 95% CI F1 [0.6400,0.8426]
  - seed44: acc 0.7534, macro-F1 0.7521, 95% CI F1 [0.6413,0.8289]
  - Mean±std: acc 0.7443±0.0233, macro-F1 0.7350±0.0268.

## Threshold
- Kalibrasi pada validation set, model final seed43. Bukan detektor non-padi.
- Trade-off (val): thr 0.50 cov 0.792 acc 0.885 F1 0.881 n=61; thr 0.75 cov 0.506 acc 0.949 F1 0.946 n=39; thr 0.95 cov 0.169 acc 1.000 F1 1.000 n=13 (n kecil, tidak stabil).
- Threshold otomatis terpilih: 0.75 (maks macro-F1 dengan coverage>=0.5). Untuk produksi, pertimbangkan threshold lebih rendah (mis. 0.50-0.60) jika menolak ~49% input tidak dapat diterima.

## Keterbatasan
- Data kecil: 50 train / 11 val / 10-11 test per kelas; metrik per kelas tidak stabil.
- Label 6 tidak dilatih; unknown hanya confidence threshold.
- Domain shift: dataset publik Bangladesh vs kondisi lokal.
- Kelas 2,3,5 single-source di sampling terpilih; risiko shortcut.
- Near-duplicate di dalam label tinggi (laporan phash<=10) walau split leakage dicegah.
- CPU-only; belum hyperparameter tuning luas / perbandingan backbone.

## Rekomendasi
- Tambah data lokal (Lombok/Indonesia), terutama label 6 dan kelas single-source.
- Kumpulkan data lapangan untuk validasi domain.
- Pertimbangkan calibration (temperature scaling) dan human-in-the-loop untuk kasus low confidence.
- Uji MobileNetV3-Large/ResNet18 hanya dengan protokol val yang sama.

## Tahap 4 (Django/DB) - yang perlu disiapkan
- Artefak: `models/best_model.pth`, `models/class_names.json`, `ml/config.py`, `ml/predict.py`.
- Kontrak predict: input path gambar -> `{label, label_id, index, confidence, is_unknown, threshold, top_k}`.
- Muat model sekali saat startup Django (singleton), jangan saat import modul request.
- Simpan di DB: path gambar, prediksi, label_id, confidence, is_unknown, top_k, threshold, model_version/seed, timestamp.
- Tampilkan disclaimer: identifikasi awal, bukan diagnosis pasti; bukan detektor non-padi.
- Sediakan UI untuk kasus "Tidak yakin": minta foto ulang/konsultasi penyuluh.
- Jangan simpan gambar sensitif tanpa kebijakan privasi; validasi upload server-side.
