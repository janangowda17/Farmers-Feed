from django import forms
from .models import CropPost


class CropPostForm(forms.ModelForm):
    class Meta:
        model = CropPost
        fields = ["crop_name", "price_per_kg", "quantity_kg", "district", "harvest_date", "description", "image"]
        widgets = {
            "harvest_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for f in self.fields.values():
            f.widget.attrs.setdefault("class", "form-control")