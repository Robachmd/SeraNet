from django.db import models
from django.utils.text import slugify

from core.models import TimeStampedModel


ETHIOPIAN_CITIES = [
    ("Addis Ababa", "Addis Ababa"),
    ("Dire Dawa", "Dire Dawa"),
    ("Adama", "Adama (Nazret)"),
    ("Hawassa", "Hawassa"),
    ("Bahir Dar", "Bahir Dar"),
    ("Gondar", "Gondar"),
    ("Mekelle", "Mekelle"),
    ("Jimma", "Jimma"),
    ("Harar", "Harar"),
    ("Debre Berhan", "Debre Berhan"),
    ("Dessie", "Dessie"),
    ("Jijiga", "Jijiga"),
    ("Shashamane", "Shashamane"),
    ("Bishoftu", "Bishoftu (Debre Zeit)"),
    ("Arba Minch", "Arba Minch"),
    ("Hosaena", "Hosaena"),
    ("Wolaita Sodo", "Wolaita Sodo"),
    ("Asella", "Asella"),
    ("Dilla", "Dilla"),
    ("Nekemte", "Nekemte"),
    ("Gambela", "Gambela"),
    ("Semera", "Semera"),
    ("Axum", "Axum"),
    ("Lalibela", "Lalibela"),
    ("remote_et", "Remote (Ethiopia)"),
]


class Field(models.Model):
    name = models.CharField(max_length=255, unique=True, db_index=True)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, blank=True, help_text="Bootstrap icon class e.g. bi-laptop")

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Department(models.Model):
    name = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField()
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="departments")

    class Meta:
        unique_together = ("name", "field")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.field.name})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Job(TimeStampedModel):
    class Level(models.TextChoices):
        ENTRY = "entry", "Entry Level"
        JUNIOR = "junior", "Junior"
        MID = "mid", "Mid-Level"
        SENIOR = "senior", "Senior"
        EXPERT = "expert", "Expert"

    class EmploymentType(models.TextChoices):
        FULL_TIME = "full_time", "Full-time"
        PART_TIME = "part_time", "Part-time"
        CONTRACT = "contract", "Contract"
        INTERNSHIP = "internship", "Internship"
        TEMPORARY = "temporary", "Temporary"

    class WorkMode(models.TextChoices):
        ONSITE = "onsite", "On-site"
        REMOTE = "remote", "Remote"
        HYBRID = "hybrid", "Hybrid"

    class SalaryType(models.TextChoices):
        MONTHLY = "monthly", "Monthly"
        YEARLY = "yearly", "Yearly"
        HOURLY = "hourly", "Hourly"
        PROJECT = "project", "Per Project"

    class PaymentMethod(models.TextChoices):
        NONE = "", "---"
        CBE_BIRR = "cbe_birr", "CBE Birr"
        M_BIRR = "m_birr", "M-Birr (M-PESA)"
        HELLO_CASH = "hello_cash", "HelloCash"
        BANK_TRANSFER = "bank_transfer", "Bank Transfer (CBE / Awash / Dashen)"

    title = models.CharField(max_length=255, db_index=True)
    slug = models.SlugField(max_length=300)
    field = models.ForeignKey(Field, on_delete=models.CASCADE, related_name="jobs")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="jobs")
    company = models.ForeignKey(
        "companies.Company", on_delete=models.CASCADE, related_name="jobs"
    )
    level = models.CharField(max_length=20, choices=Level.choices)
    employment_type = models.CharField(max_length=20, choices=EmploymentType.choices)
    work_mode = models.CharField(max_length=20, choices=WorkMode.choices, default=WorkMode.ONSITE)

    salary_visible = models.BooleanField(
        default=False,
        help_text="If enabled, salary range is shown to applicants.",
    )
    salary_min = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_max = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    salary_type = models.CharField(max_length=20, choices=SalaryType.choices, default=SalaryType.MONTHLY)

    location = models.CharField(max_length=100, choices=ETHIOPIAN_CITIES, db_index=True)
    description = models.TextField()
    requirements = models.TextField(blank=True)

    is_featured = models.BooleanField(
        default=False,
        help_text="Featured jobs appear at the top and get a highlighted badge.",
    )
    featured_payment_method = models.CharField(
        max_length=20, choices=PaymentMethod.choices, blank=True, default="",
    )
    featured_payment_ref = models.CharField(
        max_length=120, blank=True, default="",
        help_text="Transaction ID / reference for the featured-job payment.",
    )
    featured_paid = models.BooleanField(
        default=False,
        help_text="Set to True after admin verifies payment.",
    )

    is_verified = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField()

    class Meta:
        ordering = ["-is_featured", "-created_at"]
        indexes = [
            models.Index(fields=["field", "department"]),
            models.Index(fields=["level", "employment_type"]),
            models.Index(fields=["location"]),
            models.Index(fields=["is_active", "expires_at"]),
            models.Index(fields=["-is_featured", "-created_at"]),
        ]

    def __str__(self):
        return f"{self.title} at {self.company.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.title)
            slug = base
            n = 1
            while Job.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base}-{n}"
                n += 1
            self.slug = slug
        super().save(*args, **kwargs)

    @property
    def salary_display(self):
        if not self.salary_visible:
            return "Salary not disclosed"
        if self.salary_min and self.salary_max:
            return f"{self.salary_min:,.0f} - {self.salary_max:,.0f} ETB ({self.get_salary_type_display()})"
        if self.salary_min:
            return f"From {self.salary_min:,.0f} ETB ({self.get_salary_type_display()})"
        if self.salary_max:
            return f"Up to {self.salary_max:,.0f} ETB ({self.get_salary_type_display()})"
        return "Salary not disclosed"
