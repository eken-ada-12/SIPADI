from django.db import migrations


DATA = [
    {
        "label_id": 0,
        "nama": "Padi sehat",
        "nama_en": "Healthy leaf",
        "deskripsi": "Daun padi tidak menunjukkan gejala penyakit utama yang menjadi target model ini.",
        "gejala": "- Daun tampak hijau relatif seragam.\n- Tidak tampak bercak khas hawar, bercak cokelat, blas, atau gejala tungro yang jelas.\n- Kondisi ini tetap perlu dipastikan dengan foto yang jelas dan pemeriksaan lapangan bila ragu.",
        "saran_penanganan_umum": "- Pertahankan pemantauan rutin kondisi tanaman.\n- Jaga kebersihan lahan, jarak tanam, dan drainase sesuai anjuran setempat.\n- Gunakan benih/varietas yang sesuai rekomendasi setempat.\n- Konsultasikan dengan penyuluh pertanian/BPP bila muncul gejala mencurigakan.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank (informasi umum padi sehat/pengelolaan tanaman) - sumber perlu dicek. Penyuluh pertanian/BPP setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 1,
        "nama": "Hawar daun bakteri (Bacterial Leaf Blight)",
        "nama_en": "Bacterial Leaf Blight",
        "deskripsi": "Penyakit bakteri pada daun padi yang dapat menyebabkan hawar dan penurunan hasil. Identifikasi ini bersifat awal.",
        "gejala": "- Bercak/hawar memanjang pada daun, sering mulai dari tepi daun.\n- Daun dapat menguning lalu mengering pada bagian terinfeksi.\n- Gejala dapat mirip gangguan lain; perlu konfirmasi lapangan.",
        "saran_penanganan_umum": "- Gunakan varietas tahan sesuai rekomendasi wilayah.\n- Kelola pemupukan nitrogen secara seimbang; hindari kelebihan.\n- Jaga sanitasi lahan dan pengairan yang baik.\n- Pantau perkembangan gejala dan konsultasikan dengan penyuluh pertanian/BPP.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank - Bacterial blight (informasi umum) - sumber perlu dicek. BBPOPT/penyuluh pertanian setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 2,
        "nama": "Bercak cokelat (Brown Spot)",
        "nama_en": "Brown Spot",
        "deskripsi": "Penyakit jamur pada daun padi yang menimbulkan bercak cokelat. Identifikasi ini bersifat awal.",
        "gejala": "- Bercak bulat/oval berwarna cokelat pada daun.\n- Bercak dapat memiliki pusat lebih pucat/abu dengan tepi lebih gelap (tidak selalu jelas).\n- Gejala dapat memburuk pada tanaman yang kurang nutrisi atau stres.",
        "saran_penanganan_umum": "- Gunakan benih sehat dan praktik persemaian yang baik.\n- Perbaiki kesuburan tanah dan pemupukan berimbang sesuai rekomendasi setempat.\n- Jaga sanitasi sisa tanaman terinfeksi.\n- Konsultasikan dengan penyuluh pertanian/BPP untuk penanganan yang sesuai kondisi lapangan.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank - Brown spot (informasi umum) - sumber perlu dicek. Penyuluh pertanian/BPP setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 3,
        "nama": "Hawar pelepah (Sheath Blight)",
        "nama_en": "Sheath Blight",
        "deskripsi": "Penyakit jamur yang umumnya menyerang pelepah daun padi, dapat menyebar ke bagian atas tanaman. Identifikasi ini bersifat awal.",
        "gejala": "- Lesi/busuk pada pelepah dekat permukaan air atau bagian bawah tanaman.\n- Bercak dapat berwarna abu-hijau/cokelat dengan tepi tidak teratur.\n- Pada kondisi lembap, gejala dapat meluas; perlu konfirmasi lapangan.",
        "saran_penanganan_umum": "- Atur jarak tanam dan kurangi kelembapan kanopi berlebih.\n- Jaga sanitasi gulma/sisa tanaman yang dapat menjadi sumber inokulum.\n- Hindari pemupukan nitrogen berlebihan.\n- Konsultasikan dengan penyuluh pertanian/BPP untuk pengendalian yang sesuai.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank - Sheath blight (informasi umum) - sumber perlu dicek. Penyuluh pertanian/BPP setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 4,
        "nama": "Tungro",
        "nama_en": "Tungro",
        "deskripsi": "Penyakit virus pada padi yang ditularkan wereng hijau. Identifikasi dari foto daun bersifat awal dan perlu konfirmasi lapangan.",
        "gejala": "- Perubahan warna daun (menguning/oranye) dan pertumbuhan terhambat dapat terjadi.\n- Anakan berkurang dan tanaman tampak kerdil pada kasus berat.\n- Gejala dapat mirip kekurangan hara; perlu pemeriksaan lapangan/vektor.",
        "saran_penanganan_umum": "- Pantau keberadaan wereng hijau dan gejala di lahan.\n- Gunakan varietas tahan tungro bila tersedia dan sesuai rekomendasi setempat.\n- Lakukan tanam serempak/sanitasi lahan sesuai anjuran.\n- Segera konsultasikan dengan penyuluh pertanian/BPP atau Balai Proteksi Tanaman.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank - Tungro (informasi umum) - sumber perlu dicek. BBPOPT/BPTPH/penyuluh pertanian setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 5,
        "nama": "Bercak cokelat sempit (Narrow Brown Leaf Spot)",
        "nama_en": "Narrow Brown Leaf Spot",
        "deskripsi": "Penyakit jamur pada daun padi dengan bercak sempit memanjang. Identifikasi ini bersifat awal.",
        "gejala": "- Bercak sempit, memanjang, berwarna cokelat/kemerahan pada daun.\n- Bercak dapat sejajar dengan tulang daun.\n- Dapat sulit dibedakan dari bercak cokelat biasa pada foto tertentu.",
        "saran_penanganan_umum": "- Gunakan benih sehat dan varietas yang sesuai anjuran setempat.\n- Jaga keseimbangan hara dan sanitasi lahan.\n- Pantau penyebaran gejala pada pertanaman.\n- Konsultasikan dengan penyuluh pertanian/BPP untuk konfirmasi dan penanganan.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank - Narrow brown spot (informasi umum) - sumber perlu dicek. Penyuluh pertanian/BPP setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
    {
        "label_id": 7,
        "nama": "Blas (Leaf Blast)",
        "nama_en": "Rice Blast",
        "deskripsi": "Penyakit jamur penting pada padi yang dapat menyerang daun (leaf blast). Identifikasi ini bersifat awal; blas leher malai di luar cakupan model ini.",
        "gejala": "- Bercak berbentuk belah ketupat/spindel pada daun dengan pusat abu-abu dan tepi cokelat (dapat bervariasi).\n- Bercak dapat membesar dan menyatu pada serangan berat.\n- Perlu konfirmasi lapangan, terutama untuk membedakan dari bercak lain.",
        "saran_penanganan_umum": "- Gunakan varietas tahan blas sesuai rekomendasi wilayah.\n- Atur pemupukan nitrogen secara seimbang dan kelola kelembapan lahan.\n- Gunakan benih sehat dan lakukan sanitasi sumber inokulum.\n- Konsultasikan dengan penyuluh pertanian/BPP untuk tindakan pengendalian yang aman dan sesuai kondisi setempat.",
        "sumber_rujukan": "IRRI Rice Knowledge Bank - Blast (leaf/collar/node) (informasi umum) - sumber perlu dicek. BBPOPT/penyuluh pertanian setempat - sumber perlu dicek.",
        "status_verifikasi": "draft",
    },
]


def seed_penyakit(apps, schema_editor):
    Penyakit = apps.get_model('core', 'Penyakit')
    for row in DATA:
        Penyakit.objects.update_or_create(label_id=row['label_id'], defaults=row)


def unseed_penyakit(apps, schema_editor):
    Penyakit = apps.get_model('core', 'Penyakit')
    Penyakit.objects.filter(label_id__in=[0,1,2,3,4,5,7]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(seed_penyakit, unseed_penyakit),
    ]
