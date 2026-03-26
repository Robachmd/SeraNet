from django import forms
from django.contrib.auth import password_validation

from .models import CustomUser, Profile, Employment, Education, PortfolioItem


class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={"class": "form-control"}),
        label="Confirm password",
    )
    role = forms.ChoiceField(
        choices=[
            (CustomUser.Role.JOB_SEEKER, "Job Seeker"),
            (CustomUser.Role.COMPANY, "Company"),
        ],
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = CustomUser
        fields = ("email", "role")
        widgets = {
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def clean(self):
        cleaned = super().clean()
        pw = cleaned.get("password")
        pw2 = cleaned.get("password_confirm")
        if pw and pw2 and pw != pw2:
            self.add_error("password_confirm", "Passwords do not match.")
        if pw:
            password_validation.validate_password(pw)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class LoginForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={"class": "form-control"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"class": "form-control"}))


class PersonalInfoForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("full_name", "headline", "photo", "location", "phone", "languages", "experience_level")
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your full name"}),
            "headline": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. Senior Python Developer"}),
            "photo": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
            "location": forms.TextInput(attrs={"class": "form-control", "placeholder": "City, Country"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+1 234 567 8900"}),
            "languages": forms.TextInput(attrs={"class": "form-control", "placeholder": "English, Spanish, French"}),
            "experience_level": forms.Select(attrs={"class": "form-select"}),
        }


class BioForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("bio",)
        widgets = {
            "bio": forms.Textarea(attrs={
                "class": "form-control",
                "rows": 5,
                "maxlength": 2000,
                "placeholder": "Describe your professional background and what kind of projects you're looking for...",
            }),
        }


class SkillsForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("skills",)
        widgets = {
            "skills": forms.HiddenInput(),
        }


class LinksForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("github_url", "linkedin_url", "portfolio_url")
        widgets = {
            "github_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://github.com/username"}),
            "linkedin_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://linkedin.com/in/username"}),
            "portfolio_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://yourportfolio.com"}),
        }


class CVForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("cv",)
        widgets = {
            "cv": forms.ClearableFileInput(attrs={"class": "form-control", "accept": ".pdf,.doc,.docx"}),
        }


class EmploymentForm(forms.ModelForm):
    class Meta:
        model = Employment
        fields = ("company_name", "role", "start_date", "end_date", "is_current", "description")
        widgets = {
            "company_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Company name"}),
            "role": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your role / title"}),
            "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "end_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
            "is_current": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Describe your responsibilities..."}),
        }

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("is_current"):
            cleaned["end_date"] = None
        elif not cleaned.get("end_date") and not cleaned.get("is_current"):
            self.add_error("end_date", "Provide an end date or mark as current position.")
        return cleaned


class EducationForm(forms.ModelForm):
    class Meta:
        model = Education
        fields = ("institution", "degree", "field_of_study", "start_year", "graduation_year", "description")
        widgets = {
            "institution": forms.TextInput(attrs={"class": "form-control", "placeholder": "University / School"}),
            "degree": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g. B.Sc. Computer Science"}),
            "field_of_study": forms.TextInput(attrs={"class": "form-control", "placeholder": "Field of study"}),
            "start_year": forms.NumberInput(attrs={"class": "form-control", "placeholder": "2018", "min": 1950, "max": 2040}),
            "graduation_year": forms.NumberInput(attrs={"class": "form-control", "placeholder": "2022", "min": 1950, "max": 2040}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Achievements, activities..."}),
        }


class PortfolioItemForm(forms.ModelForm):
    class Meta:
        model = PortfolioItem
        fields = ("title", "item_type", "file", "external_url", "description")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Project title"}),
            "item_type": forms.Select(attrs={"class": "form-select"}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
            "external_url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 2, "placeholder": "Brief description"}),
        }


# Keep backward-compat alias
ProfileForm = PersonalInfoForm
