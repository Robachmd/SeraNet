from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models

from core.models import TimeStampedModel
from core.validators import validate_cv_file
from .managers import CustomUserManager


class CustomUser(AbstractBaseUser, PermissionsMixin):
    class Role(models.TextChoices):
        JOB_SEEKER = "job_seeker", "Job Seeker"
        COMPANY = "company", "Company"
        ADMIN = "admin", "Admin"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=Role.choices, default=Role.JOB_SEEKER)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = CustomUserManager()

    def __str__(self):
        return self.email


class Profile(TimeStampedModel):
    class ExperienceLevel(models.TextChoices):
        ENTRY = "entry", "Entry Level"
        JUNIOR = "junior", "Junior"
        MID = "mid", "Mid-Level"
        SENIOR = "senior", "Senior"
        EXPERT = "expert", "Expert"

    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name="profile")
    full_name = models.CharField(max_length=255, blank=True)
    headline = models.CharField(max_length=255, blank=True, help_text="e.g. Senior Python Developer")
    photo = models.ImageField(upload_to="profile_photos/", blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, help_text="City, Country")
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    cv = models.FileField(upload_to="cvs/", blank=True, null=True, validators=[validate_cv_file])
    experience_level = models.CharField(max_length=20, choices=ExperienceLevel.choices, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    bio = models.TextField(blank=True)
    languages = models.CharField(max_length=500, blank=True, help_text="Comma-separated languages")
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    portfolio_url = models.URLField(blank=True)
    email_verified = models.BooleanField(default=False)
    phone_verified = models.BooleanField(default=False)
    video_intro = models.FileField(upload_to="video_intros/", blank=True, null=True)

    def __str__(self):
        return f"Profile of {self.user.email}"

    def get_skills_list(self):
        if not self.skills:
            return []
        return [s.strip() for s in self.skills.split(",") if s.strip()]

    def get_languages_list(self):
        if not self.languages:
            return []
        return [lang.strip() for lang in self.languages.split(",") if lang.strip()]

    def profile_strength(self):
        """Return (percentage, list_of_missing_item_dicts).

        Each missing item has 'label' and 'action' (a JS action identifier)
        so the template can make them clickable.
        """
        checks = [
            (bool(self.full_name), "Add your full name", "personal"),
            (bool(self.headline), "Add a professional headline", "personal"),
            (bool(self.photo), "Upload a profile photo", "photo"),
            (bool(self.bio), "Write a bio", "bio"),
            (bool(self.skills), "Add your skills", "skills"),
            (bool(self.location), "Add your location", "personal"),
            (bool(self.phone), "Add your phone number", "personal"),
            (bool(self.cv), "Upload your CV", "cv"),
            (bool(self.experience_level), "Set your experience level", "personal"),
            (bool(self.languages), "Add languages you speak", "personal"),
            (self.user.employments.exists(), "Add employment history", "employment"),
            (self.user.educations.exists(), "Add education", "education"),
        ]
        done = sum(1 for ok, _, _ in checks if ok)
        missing = [
            {"label": label, "action": action}
            for ok, label, action in checks
            if not ok
        ]
        pct = int((done / len(checks)) * 100)
        return pct, missing


class Employment(TimeStampedModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="employments")
    company_name = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    start_date = models.DateField()
    end_date = models.DateField(blank=True, null=True)
    is_current = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-start_date"]

    def __str__(self):
        return f"{self.role} at {self.company_name}"


class Education(TimeStampedModel):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="educations")
    institution = models.CharField(max_length=255)
    degree = models.CharField(max_length=255)
    field_of_study = models.CharField(max_length=255, blank=True)
    start_year = models.PositiveIntegerField(blank=True, null=True)
    graduation_year = models.PositiveIntegerField(blank=True, null=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-graduation_year"]

    def __str__(self):
        return f"{self.degree} from {self.institution}"


class PortfolioItem(TimeStampedModel):
    class ItemType(models.TextChoices):
        IMAGE = "image", "Image"
        PDF = "pdf", "PDF"
        LINK = "link", "External Link"

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="portfolio_items")
    title = models.CharField(max_length=255)
    item_type = models.CharField(max_length=10, choices=ItemType.choices, default=ItemType.LINK)
    file = models.FileField(upload_to="portfolio/", blank=True, null=True)
    external_url = models.URLField(blank=True)
    description = models.TextField(blank=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "-created_at"]

    def __str__(self):
        return self.title
