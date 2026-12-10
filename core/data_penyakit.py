"""Data edukasi penyakit daun padi yang dikenali SIPADI.

Disimpan sebagai konstanta Python (bukan model/database) sesuai kebutuhan
halaman edukasi "Penyakit Padi". Urutan list menentukan urutan tampil kartu.
"""

PENYAKIT_EDUKASI = [
    {
        "nama": "Hawar daun bakteri (kresek)",
        "penyebab_singkat": "bakteri Xanthomonas oryzae pv. oryzae",
        "gejala": [
            "Bercak berair kuning kehijauan di tepi atau ujung daun yang meluas bergelombang ke arah pangkal.",
            "Daun mengering menjadi putih keabu-abuan atau seperti jerami.",
            'Pada bibit atau tanaman muda dapat terjadi "kresek": daun menggulung, layu, lalu mengering.',
            "Pada pagi hari kadang tampak embun getah bakteri berwarna kuning.",
        ],
        "penyebab": (
            "Bakteri menyebar lewat air irigasi dan hujan, percikan air, luka pada daun, "
            "serta benih atau sisa tanaman sakit. Berkembang pada kelembapan tinggi, "
            "pemupukan nitrogen berlebih, dan tanam terlalu rapat."
        ),
        "penanganan": [
            "Tanam varietas tahan dan gunakan benih sehat.",
            "Pemupukan berimbang; hindari nitrogen berlebihan.",
            "Atur jarak tanam (mis. jajar legowo) dan jaga drainase.",
            "Bersihkan gulma dan sisa tanaman sakit; hindari mengalirkan air dari petak yang terserang ke petak sehat.",
            "Bila perlu gunakan bakterisida yang dianjurkan sesuai petunjuk label dan penyuluh.",
        ],
    },
    {
        "nama": "Bercak cokelat",
        "penyebab_singkat": "jamur Bipolaris oryzae",
        "gejala": [
            "Bercak oval berwarna cokelat pada daun, sering dengan pusat abu-abu dan tepi kuning (halo).",
            "Bercak dapat menyatu sehingga daun mengering; dapat menyerang pelepah dan bulir (bulir berbercak, mutu gabah turun).",
        ],
        "penyebab": (
            "Jamur terbawa benih dan sisa tanaman. Lebih parah pada lahan miskin hara "
            "(terutama kalium dan silika), kekurangan air, atau pemupukan tidak berimbang."
        ),
        "penanganan": [
            "Perbaiki kesuburan tanah dan lakukan pemupukan berimbang (termasuk kalium).",
            "Gunakan benih sehat dan lakukan perlakuan benih.",
            "Tanam varietas yang lebih toleran.",
            "Jaga ketersediaan air dan bersihkan sisa tanaman sakit.",
            "Fungisida hanya bila perlu, sesuai anjuran penyuluh.",
        ],
    },
    {
        "nama": "Hawar pelepah",
        "penyebab_singkat": "jamur Rhizoctonia solani",
        "gejala": [
            "Bercak lonjong keabu-abuan atau kehijauan pada pelepah dekat permukaan air, dengan tepi cokelat.",
            "Bercak membesar dan menjalar naik ke pelepah dan daun atas.",
            "Dapat terbentuk sklerotia (butir kecil cokelat) pada jaringan sakit.",
        ],
        "penyebab": (
            "Jamur bertahan sebagai sklerotia di tanah dan sisa tanaman. Berkembang pada "
            "kelembapan tinggi, tanaman rapat, dan nitrogen berlebih."
        ),
        "penanganan": [
            "Atur jarak tanam agar kanopi tidak terlalu rapat.",
            "Pemupukan nitrogen berimbang.",
            "Kelola air (hindari genangan terlalu lama) dan bersihkan gulma serta sisa tanaman.",
            "Pengendalian hayati seperti Trichoderma atau Pseudomonas fluorescens dapat dipertimbangkan.",
            "Fungisida bila perlu, sesuai anjuran penyuluh.",
        ],
    },
    {
        "nama": "Tungro",
        "penyebab_singkat": "virus (RTBV dan RTSV) yang ditularkan wereng hijau",
        "gejala": [
            "Daun menguning hingga jingga, dimulai dari ujung daun.",
            "Tanaman kerdil dengan jumlah anakan berkurang.",
            "Malai kecil, tidak keluar sempurna, atau gabah hampa.",
        ],
        "penyebab": (
            "Infeksi virus yang dibawa wereng hijau (Nephotettix virescens) dari tanaman "
            "sakit atau tanaman inang lain ke tanaman sehat."
        ),
        "penanganan": [
            "Tanam varietas tahan tungro atau tahan wereng hijau.",
            "Tanam serempak dan atur pola tanam serta rotasi.",
            "Cabut dan musnahkan tanaman sakit; bersihkan singgang dan gulma inang.",
            "Pantau populasi wereng hijau dan kendalikan sesuai anjuran setempat.",
        ],
    },
    {
        "nama": "Bercak cokelat sempit",
        "penyebab_singkat": "jamur Cercospora janseana",
        "gejala": [
            "Bercak sempit memanjang berwarna cokelat kemerahan, sejajar tulang daun.",
            "Pada serangan berat daun menguning dan mengering lebih cepat, terutama pada fase generatif.",
        ],
        "penyebab": (
            "Jamur terbawa sisa tanaman dan benih. Lebih berat pada tanah kurang kalium, "
            "tanaman tua, dan pemupukan tidak berimbang."
        ),
        "penanganan": [
            "Pemupukan berimbang, terutama kalium.",
            "Gunakan benih sehat dan varietas yang lebih tahan.",
            "Bersihkan sisa tanaman dan gulma.",
            "Fungisida hanya bila perlu, sesuai anjuran penyuluh.",
        ],
    },
    {
        "nama": "Blas",
        "penyebab_singkat": "jamur Pyricularia oryzae (Magnaporthe oryzae)",
        "gejala": [
            "Bercak belah ketupat (mata) pada daun dengan pusat abu-abu dan tepi cokelat.",
            'Dapat menyerang leher malai ("blas leher") sehingga leher cokelat, patah, dan gabah hampa.',
        ],
        "penyebab": (
            "Spora jamur menyebar lewat angin. Berkembang pada kelembapan tinggi, embun "
            "lama, suhu sejuk, serta nitrogen berlebih."
        ),
        "penanganan": [
            "Tanam varietas tahan dan benih sehat.",
            "Pemupukan nitrogen berimbang dan bertahap.",
            "Tanam serempak dan hindari tanam terlambat.",
            "Pantau lahan saat fase rawan (anakan dan keluar malai).",
            "Fungisida bila perlu, sesuai anjuran penyuluh.",
        ],
    },
]
