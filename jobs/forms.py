from django import forms
from django.core.exceptions import ValidationError

from .models import Job


class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = (
            "title",
            "field",
            "department",
            "level",
            "employment_type",
            "work_mode",
            "location",
            "salary_visible",
            "salary_min",
            "salary_max",
            "salary_type",
            "is_featured",
            "featured_payment_method",
            "featured_payment_ref",
            "description",
            "requirements",
            "expires_at",
        )
        widgets = {
            "title": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. Senior Software Engineer",
            }),
            "field": forms.Select(attrs={"class": "form-select"}),
            "department": forms.Select(attrs={"class": "form-select"}),
            "level": forms.Select(attrs={"class": "form-select"}),
            "employment_type": forms.Select(attrs={"class": "form-select"}),
            "work_mode": forms.Select(attrs={"class": "form-select"}),
            "location": forms.Select(attrs={"class": "form-select"}),
            "salary_visible": forms.CheckboxInput(attrs={
                "class": "form-check-input",
                "role": "switch",
            }),
            "salary_min": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 15000",
                "min": "0",
            }),
            "salary_max": forms.NumberInput(attrs={
                "class": "form-control",
                "placeholder": "e.g. 30000",
                "min": "0",
            }),
            "salary_type": forms.Select(attrs={"class": "form-select"}),
            "is_featured": forms.CheckboxInput(attrs={
                "class": "form-check-input",
                "role": "switch",
            }),
            "featured_payment_method": forms.Select(attrs={"class": "form-select"}),
            "featured_payment_ref": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Transaction ID or reference number",
            }),
            "description": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 6,
                "placeholder": "Describe the role, responsibilities, and what makes it exciting...",
            }),
            "requirements": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 4,
                "placeholder": "List qualifications, skills, and experience needed...",
            }),
            "expires_at": forms.DateTimeInput(attrs={
                "class": "form-control",
                "type": "datetime-local",
            }),
        }

    def clean(self):
        cleaned = super().clean()
        salary_visible = cleaned.get("salary_visible")
        smin = cleaned.get("salary_min")
        smax = cleaned.get("salary_max")

        if salary_visible:
            if not smin and not smax:
                raise ValidationError(
                    "You enabled salary visibility — please enter at least a minimum or maximum salary."
                )
            if smin and smax and smin > smax:
                self.add_error("salary_min", "Minimum salary cannot exceed maximum.")

        dept = cleaned.get("department")
        field = cleaned.get("field")
        if dept and field and dept.field != field:
            self.add_error("department", "Department does not belong to the selected field.")

        is_featured = cleaned.get("is_featured")
        pay_method = cleaned.get("featured_payment_method")
        pay_ref = cleaned.get("featured_payment_ref", "").strip()

        if is_featured:
            if not pay_method:
                self.add_error(
                    "featured_payment_method",
                    "Select a payment method for the featured listing.",
                )
            if not pay_ref:
                self.add_error(
                    "featured_payment_ref",
                    "Enter the transaction reference for your payment.",
                )
        else:
            cleaned["featured_payment_method"] = ""
            cleaned["featured_payment_ref"] = ""

        return cleaned
