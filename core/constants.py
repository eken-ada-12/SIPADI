MODEL_LABEL_IDS = (0, 1, 2, 3, 4, 5, 7)

EDUKASI_LABEL_IDS = (101, 102, 103, 104, 105)

LABEL_KOREKSI_LAINNYA = 999

LABEL_KOREKSI_NON_MODEL_CHOICES = (
    (LABEL_KOREKSI_LAINNYA, "Penyakit lain / tidak ada di daftar"),
)

ALLOWED_KOREKSI_LABEL_IDS = set(MODEL_LABEL_IDS) | set(EDUKASI_LABEL_IDS) | {LABEL_KOREKSI_LAINNYA}

PENYEBAB_JAMUR = "jamur"
PENYEBAB_BAKTERI = "bakteri"
PENYEBAB_VIRUS = "virus"
PENYEBAB_TIDAK_ADA = "tidak_ada"

PENYEBAB_CHOICES = [
    (PENYEBAB_JAMUR, "Jamur"),
    (PENYEBAB_BAKTERI, "Bakteri"),
    (PENYEBAB_VIRUS, "Virus"),
    (PENYEBAB_TIDAK_ADA, "Tidak ada (sehat)"),
]

EDUKASI_PENYAKIT = [
    {
        "label_id": 101,
        "nama": "Gosong palsu (False smut)",
        "nama_en": "False smut",
        "penyebab": PENYEBAB_JAMUR,
        "dimodelkan": False,
        "deskripsi": "Penyakit jamur padi yang umumnya menyerang bagian malai/bulir. Informasi ini bersifat edukasi umum, bukan hasil identifikasi model.",
        "gejala": "- Gejala khas biasanya tampak pada bulir/malai (bukan terutama pada helaian daun).\n- Dapat muncul benjolan/bola spora pada bulir; tampilan dapat bervariasi menurut stadium.\n- Ciri lapangan perlu dicek pakar sebelum disimpulkan.",
        "saran_penanganan_umum": "- Gunakan benih sehat dan lakukan sanitasi sisa tanaman sesuai anjuran setempat.\n- Pantau kondisi tanaman dan hindari tindakan berlebihan tanpa kepastian penyebab.\n- Konsultasikan dengan penyuluh pertanian/BPP untuk konfirmasi gejala dan langkah yang sesuai kondisi setempat.",
        "sumber_rujukan": "Rujukan umum penyakit padi (IRRI/BBPOPT/BPP) - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 102,
        "nama": "Busuk batang (Stem rot)",
        "nama_en": "Stem rot",
        "penyebab": PENYEBAB_JAMUR,
        "dimodelkan": False,
        "deskripsi": "Penyakit jamur padi yang terutama menyerang batang/pelepah bagian bawah. Informasi ini bersifat edukasi umum, bukan hasil identifikasi model.",
        "gejala": "- Gejala sering muncul pada pelepah/batang dekat permukaan air atau pangkal tanaman.\n- Dapat terlihat perubahan warna/kerusakan pada pelepah/batang; tingkat keparahan bervariasi.\n- Dapat mirip gangguan lain (mis. hawar pelepah); perlu dicek pakar/penyuluh.",
        "saran_penanganan_umum": "- Jaga sanitasi lahan dan sisa jerami/tanaman sakit sesuai anjuran setempat.\n- Atur pengairan dan kepadatan tanaman sesuai rekomendasi setempat.\n- Konsultasikan dengan penyuluh pertanian/BPP untuk konfirmasi dan penanganan yang aman.",
        "sumber_rujukan": "Rujukan umum penyakit padi (IRRI/BBPOPT/BPP) - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 103,
        "nama": "Bercak garis bakteri (Bacterial leaf streak)",
        "nama_en": "Bacterial leaf streak",
        "penyebab": PENYEBAB_BAKTERI,
        "dimodelkan": False,
        "deskripsi": "Penyakit bakteri pada daun padi. Informasi ini bersifat edukasi umum, bukan hasil identifikasi model. Ini berbeda dari Bercak cokelat sempit (Narrow Brown Leaf Spot).",
        "gejala": "- Gejala umumnya berupa garis/bercak memanjang di antara tulang daun; tampilan dapat bervariasi.\n- Dapat sulit dibedakan dari hawar daun bakteri atau bercak daun lain dari foto saja.\n- Perlu pemeriksaan lapangan/pakar untuk kepastian.",
        "saran_penanganan_umum": "- Gunakan benih sehat dan varietas yang sesuai anjuran setempat.\n- Jaga sanitasi lahan dan kelola tanaman sesuai rekomendasi setempat.\n- Hindari penanganan berdasarkan tebakan foto saja; konsultasikan dengan penyuluh pertanian/BPP.",
        "sumber_rujukan": "Rujukan umum penyakit padi (IRRI/BBPOPT/BPP) - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 104,
        "nama": "Kerdil rumput (Grassy stunt)",
        "nama_en": "Rice grassy stunt virus",
        "penyebab": PENYEBAB_VIRUS,
        "dimodelkan": False,
        "deskripsi": "Penyakit virus pada padi yang memengaruhi pertumbuhan tanaman. Informasi ini bersifat edukasi umum, bukan hasil identifikasi model.",
        "gejala": "- Gejala umum dapat berupa tanaman tampak kerdil/pertumbuhan terganggu; gejala daun dapat tidak khas dari foto dekat saja.\n- Dapat mirip masalah pertumbuhan lain (mis. tungro atau gangguan hara).\n- Perlu konfirmasi lapangan/penyuluh; ciri rinci perlu dicek pakar.",
        "saran_penanganan_umum": "- Pantau kondisi pertanaman dan serangga vektor sesuai anjuran penyuluh setempat.\n- Gunakan varietas/praktik budidaya yang direkomendasikan setempat.\n- Konsultasikan dengan penyuluh pertanian/BPP atau Balai Proteksi Tanaman.",
        "sumber_rujukan": "Rujukan umum penyakit padi (IRRI/BBPOPT/BPP) - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 105,
        "nama": "Kerdil hampa (Ragged stunt)",
        "nama_en": "Rice ragged stunt virus",
        "penyebab": PENYEBAB_VIRUS,
        "dimodelkan": False,
        "deskripsi": "Penyakit virus pada padi yang memengaruhi pertumbuhan tanaman. Informasi ini bersifat edukasi umum, bukan hasil identifikasi model.",
        "gejala": "- Gejala umum dapat berupa pertumbuhan tanaman terganggu/kerdil; gejala dapat tidak spesifik dari foto daun tunggal.\n- Dapat mirip penyakit kerdil lain atau masalah pertumbuhan.\n- Perlu konfirmasi lapangan/penyuluh; ciri rinci perlu dicek pakar.",
        "saran_penanganan_umum": "- Pantau kondisi pertanaman dan vektor sesuai anjuran penyuluh setempat.\n- Gunakan varietas/praktik budidaya yang direkomendasikan setempat.\n- Konsultasikan dengan penyuluh pertanian/BPP atau Balai Proteksi Tanaman.",
        "sumber_rujukan": "Rujukan umum penyakit padi (IRRI/BBPOPT/BPP) - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
]