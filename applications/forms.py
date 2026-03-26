from django import forms

from .models import Application


class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ("cover_letter",)
        widgets = {
            "cover_letter": forms.Textarea(
                attrs={"class": "form-control", "rows": 5, "placeholder": "Why are you a good fit?"}
            ),
        }
