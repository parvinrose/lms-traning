from django import forms
from .models import Branch


class BranchForm(forms.ModelForm):
    class Meta:
        model = Branch
        fields = ["branch_name", "city", "address"]
        widgets = {
            "branch_name": forms.TextInput(attrs={
                "class": "form-control", "placeholder": "e.g. RS Puram Branch"
            }),
            "city": forms.TextInput(attrs={
                "class": "form-control", "placeholder": "e.g. Coimbatore"
            }),
            "address": forms.Textarea(attrs={
                "class": "form-control", "rows": 3,
                "placeholder": "Full address"
            }),
        }

    def clean_branch_name(self):
        name = self.cleaned_data.get("branch_name", "").strip()
        if not name:
            raise forms.ValidationError("Branch name cannot be empty.")
        return name

    def clean_city(self):
        city = self.cleaned_data.get("city", "").strip()
        if not city:
            raise forms.ValidationError("City cannot be empty.")
        return city
