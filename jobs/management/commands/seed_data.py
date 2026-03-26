import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import CustomUser
from companies.models import Company
from jobs.models import Field, Department, Job


FIELDS_AND_DEPARTMENTS = {
    "Technology": {
        "icon": "bi-laptop",
        "departments": [
            "Software Engineering",
            "Data Science",
            "DevOps",
            "Cybersecurity",
            "Product Management",
        ],
    },
    "Healthcare": {
        "icon": "bi-heart-pulse",
        "departments": [
            "Nursing",
            "Medical Research",
            "Pharmacy",
            "Public Health",
        ],
    },
    "Finance": {
        "icon": "bi-bank",
        "departments": [
            "Accounting",
            "Investment Banking",
            "Financial Analysis",
            "Risk Management",
        ],
    },
    "Education": {
        "icon": "bi-mortarboard",
        "departments": [
            "Teaching",
            "Curriculum Design",
            "Educational Technology",
        ],
    },
    "Engineering": {
        "icon": "bi-gear",
        "departments": [
            "Mechanical Engineering",
            "Electrical Engineering",
            "Civil Engineering",
            "Chemical Engineering",
        ],
    },
    "Marketing": {
        "icon": "bi-megaphone",
        "departments": [
            "Digital Marketing",
            "Brand Management",
            "Content Strategy",
            "SEO/SEM",
        ],
    },
    "Legal": {
        "icon": "bi-briefcase",
        "departments": [
            "Corporate Law",
            "Intellectual Property",
            "Compliance",
        ],
    },
    "Design": {
        "icon": "bi-palette",
        "departments": [
            "UX Design",
            "Graphic Design",
            "Product Design",
            "Interior Design",
        ],
    },
}

SAMPLE_COMPANIES = [
    {"name": "TechNova Inc.", "email": "hr@technova.com", "description": "Leading software company building next-gen solutions."},
    {"name": "GlobalHealth Corp", "email": "careers@globalhealth.com", "description": "Innovating healthcare delivery worldwide."},
]

LEVELS = [c[0] for c in Job.Level.choices]
EMPLOYMENT_TYPES = [c[0] for c in Job.EmploymentType.choices]
WORK_MODES = [c[0] for c in Job.WorkMode.choices]
SALARY_TYPES = [c[0] for c in Job.SalaryType.choices]

LOCATIONS = [
    "New York, NY",
    "San Francisco, CA",
    "London, UK",
    "Berlin, Germany",
    "Toronto, Canada",
    "Remote",
    "Austin, TX",
    "Chicago, IL",
    "Sydney, Australia",
    "Singapore",
]

JOB_TEMPLATES = [
    "{level} {dept} Specialist",
    "{dept} Analyst",
    "{dept} Manager",
    "{dept} Lead",
    "Senior {dept} Engineer",
    "{dept} Coordinator",
    "Head of {dept}",
    "{dept} Associate",
    "{dept} Consultant",
]


class Command(BaseCommand):
    help = "Seed the database with sample fields, departments, companies, and jobs"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Clear existing data first")

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing data...")
            Job.objects.all().delete()
            Department.objects.all().delete()
            Field.objects.all().delete()
            Company.objects.all().delete()
            CustomUser.objects.filter(is_superuser=False).delete()

        # Admin user
        if not CustomUser.objects.filter(email="admin@seranet.com").exists():
            CustomUser.objects.create_superuser(
                email="admin@seranet.com", password="admin1234"
            )
            self.stdout.write(self.style.SUCCESS("Created admin user: admin@seranet.com / admin1234"))

        # Job seeker users
        seekers = []
        for i, (email, name, skills, level) in enumerate([
            ("alice@example.com", "Alice Johnson", "Python, Django, SQL, REST APIs", "mid"),
            ("bob@example.com", "Bob Smith", "JavaScript, React, Node.js, TypeScript", "senior"),
            ("carol@example.com", "Carol Williams", "Data Analysis, Python, Machine Learning", "junior"),
        ]):
            user, created = CustomUser.objects.get_or_create(
                email=email, defaults={"role": "job_seeker"}
            )
            if created:
                user.set_password("seeker1234")
                user.save()
                user.profile.full_name = name
                user.profile.skills = skills
                user.profile.experience_level = level
                user.profile.save()
                self.stdout.write(f"  Created seeker: {email}")
            seekers.append(user)

        # Company users & companies
        companies = []
        for i, info in enumerate(SAMPLE_COMPANIES):
            email = f"company{i+1}@seranet.com"
            user, created = CustomUser.objects.get_or_create(
                email=email, defaults={"role": "company"}
            )
            if created:
                user.set_password("company1234")
                user.save()

            company, _ = Company.objects.get_or_create(
                user=user,
                defaults={
                    "name": info["name"],
                    "email": info["email"],
                    "description": info["description"],
                    "is_verified": True,
                },
            )
            companies.append(company)
            self.stdout.write(f"  Created company: {info['name']} ({email})")

        # Fields & departments
        all_departments = []
        for field_name, data in FIELDS_AND_DEPARTMENTS.items():
            field, _ = Field.objects.get_or_create(
                name=field_name, defaults={"icon": data["icon"]}
            )
            for dept_name in data["departments"]:
                dept, _ = Department.objects.get_or_create(
                    name=dept_name, field=field
                )
                all_departments.append(dept)
            self.stdout.write(f"  Field: {field_name} ({len(data['departments'])} departments)")

        # Generate jobs
        job_count = 0
        for dept in all_departments:
            num_jobs = random.randint(1, 3)
            for _ in range(num_jobs):
                level = random.choice(LEVELS)
                template = random.choice(JOB_TEMPLATES)
                title = template.format(level=level.title(), dept=dept.name.split()[0])

                salary_base = random.randint(40, 150) * 1000
                Job.objects.get_or_create(
                    title=title,
                    department=dept,
                    company=random.choice(companies),
                    defaults={
                        "field": dept.field,
                        "level": level,
                        "employment_type": random.choice(EMPLOYMENT_TYPES),
                        "work_mode": random.choice(WORK_MODES),
                        "salary_min": salary_base,
                        "salary_max": salary_base + random.randint(10, 50) * 1000,
                        "salary_type": "yearly",
                        "location": random.choice(LOCATIONS),
                        "description": (
                            f"We are looking for a talented {title} to join our "
                            f"{dept.name} team. This is an exciting opportunity to work "
                            f"on cutting-edge projects in the {dept.field.name} industry."
                        ),
                        "requirements": (
                            f"- Experience in {dept.name}\n"
                            f"- Strong communication skills\n"
                            f"- Bachelor's degree or equivalent experience\n"
                            f"- Team player with a growth mindset"
                        ),
                        "is_verified": random.choice([True, True, False]),
                        "expires_at": timezone.now() + timedelta(days=random.randint(14, 90)),
                    },
                )
                job_count += 1

        self.stdout.write(self.style.SUCCESS(f"\nSeed complete: {job_count} jobs created across {len(all_departments)} departments."))
        self.stdout.write(self.style.SUCCESS("\nTest credentials:"))
        self.stdout.write("  Admin:   admin@seranet.com / admin1234")
        self.stdout.write("  Company: company1@seranet.com / company1234")
        self.stdout.write("  Seeker:  alice@example.com / seeker1234")
