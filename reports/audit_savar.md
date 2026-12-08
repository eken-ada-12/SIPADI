# Audit Dataset Savar (RiceLeafBD Savar) - SIPADI

- **Tanggal audit:** 2026-12-02
- **Lokasi data:** `data-gambar/RiceLeafBD_Savar/RiceLeafBD/{Blast,Narrow_Brown_Spot,Normal_Leaf,Sheath_Blight,Tungro}`
- **Sifat:** read-only terhadap data mentah; tidak ada file dataset/model yang diubah/dipindah/dihapus.
- **Dasar resmi yang dikutip:** halaman dataset Mendeley `10.17632/sjkptpgv79.1` (2.545 gambar; komposisi per kelas dari konteks tugas).
- **Catatan keterbatasan:** PDF deskripsi resmi **tidak dapat dibaca** pada audit ini (tidak ada pustaka PDF di venv dan instalasi paket dilarang). Angka resmi 2.545 dan komposisinya **belum diverifikasi langsung dari PDF**; angka tersebut dipakai sebagai pembanding yang diberikan, bukan hasil ekstraksi PDF.

---

## 1. Ringkasan Eksekutif

1. **3150 file** di folder Savar semuanya terbaca sebagai **JPEG/RGB 300x300**, tanpa EXIF (make/model/datetime kosong), ukuran file sekitar **0,003-0,015 MB**. Tidak ada variasi resolusi antarkelas. Ini menunjukkan salinan lokal adalah **versi yang sudah dinormalisasi/di-resize ke 300x300**, bukan file kamera asli.
2. Selisih **605** file (3150 vs 2545) **tidak searah**: Blast +381, Narrow Brown Spot +147, Sheath Blight +172, tetapi Tungro -6 dan Normal Leaf -89. Pola ini **tidak konsisten dengan augmentasi sederhana** (augmentasi hanya menambah, tidak mengurangi kelas lain).
3. Deduplikasi near-duplicate **tidak menyelesaikan selisih**. Bahkan pada threshold konservatif T=6, estimasi unik masih: Blast 474 (resmi 339), NBS 358 (329), Normal 586 (923), Sheath 507 (454), Tungro 368 (500). Jadi ada kelas yang tetap kelebihan dan kelas lain tetap kekurangan.
4. Mayoritas near-duplicate adalah **burst foto berurutan** (jeda <=10 detik), bukan turunan rotasi/flip. Pasangan non-identitas (transformasi) pada jarak <=4 hanya **2 pasangan** (keduanya Blast, rot270, jeda >60 detik); pada jarak <=6 ada **19 pasangan**. Tidak ada bukti bahwa augmentasi masif menjelaskan kelebihan 605 file.
5. Konflik lintas kelas yang **kuat dan kredibel** hanya **4 pasangan** pada jarak <=4, semuanya **Narrow Brown Spot vs Normal Leaf**, dengan nama file berjeda 1-3 detik. Ini kandidat kuat label noise/ambiguasi, bukan bukti augmentasi.
6. Dampak ke dataset terpilih: dari **227** gambar Savar yang dipakai, pada T=6 sebanyak **92** berada di grup near-duplicate within-class, **4** terflag grup lintas kelas tetapi semuanya bertipe **lemah (d=6; sebagian transform-only)** dan bukan 4 pasangan kuat d<=4, serta **1 grup terindikasi bocor lintas split** (5 gambar Sheath Blight train/val, terhubung via satu tepi rot90 yang tidak tertangkap pengelompokan identity-only). **Tidak ada gambar terpilih yang termasuk 4 pasangan kuat NBS vs Normal.**

**Kesimpulan utama:** selisih 3150 vs 2545 **sebagian dapat dijelaskan oleh duplikat/burst dan kemungkinan perbedaan versi/split**, tetapi **tidak dapat dijelaskan hanya oleh augmentasi atau duplikasi**. Penyebab pasti **TIDAK DAPAT DIPASTIKAN** tanpa manifest/hash resmi tingkat file dari penyedia dataset.

---

## 2. Metode dan Batasan

### 2.1 Metode
- Enumerasi 3150 file gambar; pembacaan metadata dengan Pillow (format, mode, ukuran, EXIF).
- MD5 untuk duplikat byte-identik.
- Perceptual hash (pHash) `hash_size=8` (64 bit).
- Pencocokan **transform-aware**: 8 transformasi dihedral (identity, flipH, flipV, rot90, rot180, rot270, transpose, transverse). Untuk setiap pasangan `i<j`, dihitung jarak Hamming minimum antara transform(i) dan identity(j).
- Ambang T = 0,2,4,6,8,10,12; grup near-duplicate dibentuk dengan union-find pada tepi `d <= T`.
- Klasifikasi waktu dari timestamp di nama file: `burst_same_session` (jeda pendek), `same_date_spread`, `cross_date`, `unknown_time`.
- Analisis lintas kelas pada grup yang sama, lalu pemetaan ke `dataset/manifest.csv` untuk melihat gambar yang `selected` dan split-nya.
- Artefak analisis (di luar repo): `C:\Users\LENOVO\AppData\Local\Temp\opencode\audit_savar2.py`, `audit_savar2.json`, `savar_cache.pkl`, `pairs.py`.

### 2.2 Batasan penting
- Tidak ada **ground truth** pasangan duplikat; ambang pHash tidak dapat divalidasi sempurna.
- Semua gambar 300x300; pada resolusi rendah, pHash 64-bit memiliki daya diskriminasi terbatas. Transform-aware matching meningkatkan peluang **false positive**.
- T=10 terbukti **over-merge** (grup besar akibat chaining dan burst); T=10 **tidak layak** untuk klaim jumlah unik/konflik.
- Tidak dilakukan inspeksi visual manual pada laporan ini; klaim "duplikat sejati" vs "daun mirip" untuk pasangan non-identitas harus diverifikasi manusia.
- PDF resmi tidak terbaca; komposisi resmi 2.545 berasal dari konteks/halaman dataset, bukan verifikasi PDF.
- Tidak ada file dataset yang diubah. `scripts/prepare_dataset.py` tidak dijalankan ulang (dry-run pun menulis manifest/report).

---

## 3. Jumlah dan Metadata

### 3.1 Perbandingan jumlah resmi vs lokal

| Kelas | Resmi (konteks) | Lokal | Selisih (lokal - resmi) |
|---|---:|---:|---:|
| Blast | 339 | 720 | **+381** |
| Narrow Brown Spot | 329 | 476 | **+147** |
| Normal Leaf | 923 | 834 | **-89** |
| Sheath Blight | 454 | 626 | **+172** |
| Tungro | 500 | 494 | **-6** |
| **Total** | **2545** | **3150** | **+605** |

### 3.2 Metadata teknis

| Kelas | Resolusi | Format/mode | EXIF make/model/datetime | Ukuran file (MB) |
|---|---|---|---|---|
| Blast | 300x300 (720/720) | JPEG/RGB | 0/0/0 | 0,003-0,015 (median 0,006) |
| Narrow Brown Spot | 300x300 (476/476) | JPEG/RGB | 0/0/0 | 0,004-0,010 (median 0,006) |
| Normal Leaf | 300x300 (834/834) | JPEG/RGB | 0/0/0 | 0,003-0,011 (median 0,007) |
| Sheath Blight | 300x300 (626/626) | JPEG/RGB | 0/0/0 | 0,004-0,014 (median 0,008) |
| Tungro | 300x300 (494/494) | JPEG/RGB | 0/0/0 | 0,003-0,013 (median 0,007) |

**Implikasi:** seluruh koleksi lokal berada pada satu resolusi seragam dan sudah kehilangan EXIF. Ini konsisten dengan **preprocessing/resize oleh penyedia atau pihak yang mengemas ulang**, bukan file kamera mentah. Apakah resize dilakukan penyedia resmi atau pihak lain **TIDAK DAPAT DIPASTIKAN** dari data ini.

### 3.3 Pola nama dan tanggal

| Kelas | Gaya nama (jumlah) | Tanggal dari nama |
|---|---|---|
| Blast | `IMG_dt` 439; `IMG_compact` 204; `IMG_dt_suffix` 51; `IMG_compact_suffix` 25; OTHER 1 | 20241103 (720) |
| Narrow Brown Spot | `IMG_dt` 443; `IMG_dt_suffix` 33 | 20241031 (476) |
| Normal Leaf | `IMG_dt` 558; `IMG_compact` 178; `IMG_dt_suffix` 68; `IMG_compact_suffix` 30 | 20241031 (604); 20241103 (230) |
| Sheath Blight | `IMG_dt` 601; `IMG_dt_suffix` 12; `PXL_dt_ns` 6; `IMG_dt+copy` 4; `IMG_dt+copy+paren` 2; OTHER 1 | 20241029 (586); 20241031 (40) |
| Tungro | `IMG_dt` 312; `IMG_compact` 167; `IMG_dt_suffix` 8; `IMG_compact_suffix` 7 | 20241103 (494) |

**Implikasi:** ada **lebih dari satu konvensi penamaan/perangkat** di dalam beberapa kelas (mis. `IMG_...` vs `IMG` compact, dan `PXL_...` pada Sheath Blight). Ini menunjukkan **lebih dari satu sesi/perangkat/sumber**, tetapi **bukan bukti augmentasi**. Sheath Blight juga memiliki 2 grup nama bervarian (`- Copy`, `- Copy (2)`, `- Copy (3)`).

---

## 4. Duplikat dan Near-Duplicate

### 4.1 Duplikat byte-identik (MD5)
- 3150 file, **3147 MD5 unik**, yaitu **3 file ekstra** duplikat.
- Dua grup:
  1. `IMG_20241029_124634 - Copy (2).jpg`, `IMG_20241029_124634 - Copy (3).jpg`, `IMG_20241029_124634.jpg` (3 file, 1 unik).
  2. `IMG_20241029_140418 - Copy.jpg`, `IMG_20241029_140418.jpg` (2 file, 1 unik).
- Keduanya di Sheath Blight.

### 4.2 Estimasi jumlah unik dengan transform-aware pHash

| T | Blast | NBS | Normal | Sheath | Tungro | Total unik |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 700 | 466 | 810 | 600 | 478 | 3054 |
| 2 | 608 | 428 | 726 | 563 | 437 | 2762 |
| 4 | 535 | 392 | 655 | 529 | 389 | 2500 |
| 6 | 474 | 358 | 586 | 507 | 368 | 2293 |
| 8 | 432 | 321 | 519 | 483 | 339 | 2094 |
| 10 | 369 | 266 | 453 | 465 | 323 | 1876 |
| 12 | 276 | 203 | 343 | 412 | 286 | 1520 |
| **Resmi** | **339** | **329** | **923** | **454** | **500** | **2545** |

Catatan:
- T=0 adalah dedup pHash identity exact (belum tentu MD5 sama).
- T=10 dan T=12 **over-merge** karena chaining burst + transformasi; angka uniknya tidak boleh dipakai sebagai klaim final.
- T=6 dipakai sebagai skenario **konservatif** untuk laporan ini.

### 4.3 Ringkasan grup pada T=6

| Kelas | Grup | Burst | Same-date spread | Cross-date | Mixed style | Grup dengan tepi non-identitas | Grup terbesar |
|---|---:|---:|---:|---:|---:|---:|---:|
| Blast | 192 | 189 | 3 | 0 | 46 | 3 | 6 |
| Narrow Brown Spot | 90 | 88 | 2 | 0 | 22 | 3 | 5 |
| Normal Leaf | 181 | 178 | 2 | 1 | 62 | 2 | 7 |
| Sheath Blight | 55 | 55 | 0 | 0 | 2 | 1 | 21 |
| Tungro | 106 | 106 | 0 | 0 | 10 | 3 | 4 |

**Interpretasi:** mayoritas grup adalah **burst** (foto berurutan dalam sesi yang sama), bukan kumpulan gambar hasil rotasi/flip. Grup Sheath Blight terbesar (21 gambar, span 85 detik, min_d 0) adalah burst panjang yang terhubung oleh satu tepi rot90.

### 4.4 Pasangan non-identitas (kandidat turunan transformasi)

| Ambang | Blast | NBS | Normal | Sheath | Tungro | Total |
|---|---:|---:|---:|---:|---:|---:|
| d<=4 | 2 | 0 | 0 | 0 | 0 | **2** |
| d<=6 | 6 | 5 | 4 | 1 | 3 | **19** |

- Pada d<=4 hanya ada 2 pasangan, keduanya Blast, transformasi `rot270`, jeda >60 detik:
  - `IMG_20241103_120913.jpg` vs `IMG_20241103_123525.jpg` (d=4, identity d=34)
  - `IMG_20241103_120913.jpg` vs `IMG_20241103_123526_1.jpg` (d=4, identity d=32)
- Pada d<=6, pasangan non-identitas tersebar dan sebagian besar berjeda >60 detik atau lintas tanggal. Ini **kandidat** gambar yang sama setelah rotasi/flip, tetapi pada 300x300 dan pHash 64-bit **tidak dapat dipastikan tanpa inspeksi visual**.
- Tidak ditemukan pola augmentasi sistematis (mis. banyak pasangan rot90/flip dengan nama berurutan) yang cukup untuk menjelaskan kelebihan ratusan file.

---

## 5. Konflik Lintas Kelas

### 5.1 Pasangan kuat (d<=4)
Hanya **4 pasangan**, semuanya **Narrow Brown Spot vs Normal Leaf**, semuanya identity (bukan transformasi):

| d | File A (NBS) | File B (Normal) | Jeda timestamp |
|---:|---|---|---:|
| 0 | `IMG_20241031_140745.jpg` | `IMG_20241031_140742.jpg` | 3 detik |
| 2 | `IMG_20241031_141307.jpg` | `IMG_20241031_141309.jpg` | 2 detik |
| 4 | `IMG_20241031_133911.jpg` | `IMG_20241031_133910.jpg` | 1 detik |
| 4 | `IMG_20241031_135802.jpg` | `IMG_20241031_135803.jpg` | 1 detik |

**Interpretasi:** pasangan ini adalah foto berurutan dari sesi/tanaman yang sama tetapi diberi label berbeda. Kandidat kuat **label noise/ambiguasi gejala** (NBS vs Normal). Bukan bukti augmentasi.

### 5.2 Ambang lebih longgar

| T | Grup lintas kelas | Gambar terlibat | Catatan |
|---:|---:|---:|---|
| 4 | 4 | 8 | Semua NBS vs Normal; kredibel. |
| 6 | 18 | 57 | Sebagian besar berasal dari transform-only match dengan identity distance 26-36; kemungkinan besar **false positive**. |
| 10 | 111 | 493 | Chaining masif; **tidak layak** untuk klaim konflik. |

Untuk klaim konflik lintas kelas, gunakan **d<=4 identity** sebagai bukti kuat, dan perlakukan T=6 sebagai daftar **kandidat untuk ditinjau**, bukan vonis.

---

## 6. Dampak ke Dataset Terpilih (227 gambar Savar)

Komposisi 227 gambar Savar yang `selected` di `dataset/manifest.csv`:

| Label | Jumlah |
|---:|---:|
| 0 (Normal/Sehat) | 24 |
| 3 (Sheath Blight) | 72 |
| 4 (Tungro) | 24 |
| 5 (Narrow Brown Spot) | 71 |
| 7 (Blast) | 36 |
| **Total** | **227** |

### 6.1 T=6 (konservatif)
- **92** gambar terpilih berada dalam grup near-duplicate within-class.
  - Label 3: 19; label 5: 28; label 0: 14; label 4: 10; label 7: 21.
- **4** gambar terpilih terflag grup lintas kelas, tetapi **semuanya lemah (d=6; sebagian transform-only, identity distance 26-30)**:
  - label 5: 3 gambar; label 0: 1 gambar.
  - 4 pasangan kuat NBS vs Normal (d<=4) **tidak termasuk** 227 gambar terpilih. Jadi dataset terpilih **tidak memiliki konflik lintas kelas kuat**; 4 flag ini perlu ditinjau tetapi kemungkinan false positive.
- **1 grup terindikasi bocor lintas split**: 5 gambar Sheath Blight terpilih tersebar di **train dan val**:
  - `IMG_20241029_120629.jpg` (train)
  - `IMG_20241029_120640.jpg` (train)
  - `IMG_20241029_120644.jpg` (train)
  - `IMG_20241029_120740.jpg` (val)
  - `IMG_20241029_120752.jpg` (train)
  - Grup berukuran 21 ini (min_d 0, span 85 detik) terhubung oleh satu tepi **rot90**. Pengelompokan identity-only pada `prepare_dataset.py` tidak menangkap tepi tersebut, sehingga subgroup bisa jatuh ke split berbeda. Status: **terindikasi kuat**, tetapi tetap perlu verifikasi visual karena penghubungnya transformasi.

### 6.2 T=10 (pembanding, tidak dipakai sebagai klaim final)
- 131 gambar terpilih di grup within-class; 31 terflag lintas kelas; 5 grup terindikasi bocor lintas split.
- Angka ini membesar terutama karena over-merge/chaining dan transform-only false positive.

### 6.3 Daftar path lengkap 227 gambar
- Sumber daftar: `dataset/manifest.csv`.
- Filter: baris dengan `source_id = mendeley_sjkptpgv79` dan kolom `split` terisi (`train`/`val`/`test`); total 227 baris.
- Path asal ada di kolom `path_source`; path tujuan ada di kolom `path_new`. Empat pasangan kuat NBS vs Normal **tidak** termasuk daftar ini.
- Path yang terflag T=6 (92 within-class, 4 lintas kelas lemah, 5 Sheath leak) bisa diambil dengan filter tambahan pada manifest; contoh path kunci sudah dicantumkan di 6.1.

---

## 7. Apakah Selisih 605 Dapat Dijelaskan?

**Tidak sepenuhnya.**

Bukti yang mendukung penjelasan sebagian:
- Ada duplikat byte-identik (3 file ekstra) dan grup nama varian Sheath (5 file).
- Ada burst/near-duplicate yang dapat dikurangi; T=6 menurunkan total estimasi unik dari 3150 menjadi 2293.
- Ada indikasi lebih dari satu sesi/perangkat (gaya nama `IMG_...`, `IMG` compact, `PXL_...`; Sheath memiliki dua tanggal).

Bukti yang menolak penjelasan "hanya augmentasi/duplikasi":
- Selisih **tidak searah**: 3 kelas kelebihan, 2 kelas kekurangan. Augmentasi tidak mungkin mengurangi Tungro (-6) atau Normal (-89).
- Bahkan setelah dedup agresif T=6, Blast/NBS/Sheath masih **di atas** angka resmi, sedangkan Normal/Tungro masih **di bawah**.
- Pasangan transformasi non-identitas pada d<=4 hanya 2; augmentasi rotasi/flip tidak masif.
- Semua file sudah 300x300 tanpa EXIF; versi lokal tampak seperti **salinan terproses**, bukan kumpulan file asli yang sama persis dengan hitungan resmi.

**Kesimpulan:** selisih 605 paling mungkin disebabkan oleh **perbedaan versi/komposisi/split dataset** (mis. versi resmi yang dihitung berbeda, subset yang tidak lengkap untuk Normal/Tungro, atau tambahan file pada Blast/NBS/Sheath), bukan oleh augmentasi. **Penyebab pasti TIDAK DAPAT DIPASTIKAN** tanpa manifest resmi tingkat file (daftar nama/ukuran/hash) atau PDF yang bisa dibaca.

---

## 8. Rekomendasi

1. **Gunakan T=6 sebagai ambang konservatif** untuk pelaporan near-duplicate. Jangan memakai T=10/T=12 untuk klaim jumlah unik atau konflik.
2. **Tambahkan pengelompokan transform-aware** (8 dihedral) dan **burst grouping berbasis timestamp** (mis. jeda <=10 detik) ke proses near-duplicate/group-split. Saat ini `--phash-threshold 0` (dedup exact) dan `--near-dup-threshold 10` (identity-only) belum menangkap grup yang terhubung via rotasi/flip.
3. **Tinjau manual 4 pasangan NBS vs Normal** (d<=4) untuk memutuskan label yang benar; ini kandidat label noise nyata.
4. **Perbaiki 1 kebocoran split T=6**: grup Sheath 21 gambar yang tersebar train/val. Jika group-split diperbaiki, gambar-gambar ini harus berada dalam satu split.
5. **Jangan klaim augmentasi** sebagai penyebab selisih 605. Jika perlu rekonsiliasi angka, minta **manifest resmi tingkat file** atau PDF/konten halaman yang dapat dibaca.
6. Untuk publikasi/evaluasi, pertimbangkan **mengecualikan** gambar yang berada di grup near-duplicate besar atau **group-split** seluruh grup, lalu materialisasi ulang dataset dan evaluasi ulang. Langkah ini belum dilakukan pada audit ini (read-only).
7. Tetap catat status lisensi Savar sebagai **TBD** sampai verifikasi sumber; audit ini tidak mengubah status lisensi.

---

## 9. Daftar "TIDAK DAPAT DIPASTIKAN"

- Apakah resize ke 300x300 dan penghapusan EXIF dilakukan oleh penyedia resmi atau pihak lain.
- Apakah pasangan non-identitas d<=6 benar-benar gambar yang sama setelah rotasi/flip atau hanya daun mirip (perlu inspeksi visual).
- Penyebab pasti selisih 605 dan apakah versi resmi 2545 menggunakan definisi/komposisi yang sama.
- Apakah 4 pasangan NBS vs Normal adalah label noise, ambiguasi gejala, atau kesalahan penamaan; perlu review pakar.
- Apakah ada file yang hilang dari Normal/Tungro atau tambahan pada Blast/NBS/Sheath dibanding versi resmi.

---

## 10. Rujukan Bukti

- `dataset/manifest.csv` - 3150 baris Savar; status `selected`/split; MD5 dan pHash.
- `reports/savar_name_patterns.json` - pola nama lama (pembanding).
- `reports/near_duplicates.csv`, `reports/cross_label_duplicates.csv`, `reports/split_leakage.csv` - artefak pipeline sebelumnya.
- `scripts/prepare_dataset.py` - konfigurasi dedup/group-split yang berlaku (tidak diubah).
- `docs/AUDIT_STATUS_20261202.md` - audit status proyek.
- `docs/KEPUTUSAN_DAN_TERBUKA.md` - keputusan dan pertanyaan terbuka (P2/P3 diperbarui).
