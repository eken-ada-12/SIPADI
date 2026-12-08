from django.db import migrations, models


PENYEBAB_MAP = {
    0: "tidak_ada",
    1: "bakteri",
    2: "jamur",
    3: "jamur",
    4: "virus",
    5: "jamur",
    7: "jamur",
}

NBS_NOTE = "Ini berbeda dari Bercak garis bakteri (Bacterial leaf streak)."


def set_penyebab_dimodelkan(apps, schema_editor):
    Penyakit = apps.get_model("core", "Penyakit")
    for label_id, penyebab in PENYEBAB_MAP.items():
        Penyakit.objects.filter(label_id=label_id).update(penyebab=penyebab, dimodelkan=True)
    # Klarifikasi penamaan label 5 (hanya tambah kalimat jika belum ada; tidak menimpa teks lain).
    for p in Penyakit.objects.filter(label_id=5):
        if NBS_NOTE.lower() not in (p.deskripsi or "").lower():
            p.deskripsi = ((p.deskripsi or "").rstrip() + "\n\n" + NBS_NOTE).strip()
            p.save(update_fields=["deskripsi"])


def noop_reverse(apps, schema_editor):
    # Reverse aman: field akan dihapus oleh reverse schema migration.
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("core", "0004_prediksi_analysis_meta_prediksi_jumlah_foto_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="penyakit",
            name="penyebab",
            field=models.CharField(
                choices=[("jamur", "Jamur"), ("bakteri", "Bakteri"), ("virus", "Virus"), ("tidak_ada", "Tidak ada (sehat)")],
                default="tidak_ada",
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name="penyakit",
            name="dimodelkan",
            field=models.BooleanField(default=False),
        ),
        migrations.RunPython(set_penyebab_dimodelkan, noop_reverse),
    ]
