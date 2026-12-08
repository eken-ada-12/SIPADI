from django import forms
from .models import UmpanBalik, Penyakit


class IdentifikasiForm(forms.Form):
    foto_1 = forms.FileField(
        label="Foto 1 - Area gejala/sebaran gejala",
        required=True,
        error_messages={"required": "Foto 1 wajib diisi."},
    )
    foto_2 = forms.FileField(
        label="Foto 2 - Daun padi secara keseluruhan",
        required=True,
        error_messages={"required": "Foto 2 wajib diisi."},
    )
    foto_3 = forms.FileField(
        label="Foto 3 - Batang padi area gejala/sebaran gejala",
        required=True,
        error_messages={"required": "Foto 3 wajib diisi."},
    )


class UmpanBalikForm(forms.ModelForm):
    class Meta:
        model = UmpanBalik
        fields = ["hasil_sesuai", "label_koreksi", "catatan"]
        widgets = {
            "hasil_sesuai": forms.Select(attrs={"class": "form-select"}),
            "label_koreksi": forms.Select(attrs={"class": "form-select"}),
            "catatan": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Catatan tambahan (opsional)"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        choices = [("", "Pilih label koreksi (opsional)")]
        for p in Penyakit.objects.filter(label_id__in=[0,1,2,3,4,5,7]).order_by("label_id"):
            choices.append((p.label_id, f"{p.label_id} - {p.nama}"))
        self.fields["label_koreksi"].required = False
        self.fields["label_koreksi"].widget = forms.Select(attrs={"class": "form-select"}, choices=choices)
        self.fields["hasil_sesuai"].widget.attrs.update({"class": "form-select"})
