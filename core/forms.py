from django import forms
from .models import UmpanBalik, Penyakit
from .constants import (
    ALLOWED_KOREKSI_LABEL_IDS,
    EDUKASI_LABEL_IDS,
    LABEL_KOREKSI_LAINNYA,
    LABEL_KOREKSI_NON_MODEL_CHOICES,
    MODEL_LABEL_IDS,
)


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
        for p in Penyakit.objects.filter(dimodelkan=True, label_id__in=list(MODEL_LABEL_IDS)).order_by("label_id"):
            choices.append((p.label_id, f"{p.label_id} - {p.nama}"))
        for label_id, label in LABEL_KOREKSI_NON_MODEL_CHOICES:
            choices.append((label_id, label))
        for p in Penyakit.objects.filter(dimodelkan=False, label_id__in=list(EDUKASI_LABEL_IDS)).order_by("label_id"):
            choices.append((p.label_id, f"{p.nama} (belum dimodelkan)"))
        self.fields["label_koreksi"].required = False
        self.fields["label_koreksi"].widget = forms.Select(attrs={"class": "form-select"}, choices=choices)
        self.fields["hasil_sesuai"].widget.attrs.update({"class": "form-select"})

    def clean_label_koreksi(self):
        value = self.cleaned_data.get("label_koreksi")
        if value in (None, ""):
            return None
        if value not in ALLOWED_KOREKSI_LABEL_IDS:
            raise forms.ValidationError("Label koreksi tidak valid.")
        if value in EDUKASI_LABEL_IDS and not Penyakit.objects.filter(label_id=value, dimodelkan=False).exists():
            raise forms.ValidationError("Label koreksi tidak valid.")
        return value
