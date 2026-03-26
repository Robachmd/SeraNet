import django_filters

from .models import Job, Field, Department, ETHIOPIAN_CITIES


class JobFilter(django_filters.FilterSet):
    field = django_filters.ModelChoiceFilter(queryset=Field.objects.all())
    department = django_filters.ModelChoiceFilter(queryset=Department.objects.all())
    level = django_filters.ChoiceFilter(choices=Job.Level.choices)
    employment_type = django_filters.ChoiceFilter(choices=Job.EmploymentType.choices)
    work_mode = django_filters.ChoiceFilter(choices=Job.WorkMode.choices)
    location = django_filters.ChoiceFilter(choices=[("", "All Cities")] + ETHIOPIAN_CITIES)
    salary_min = django_filters.NumberFilter(field_name="salary_min", lookup_expr="gte")
    salary_max = django_filters.NumberFilter(field_name="salary_max", lookup_expr="lte")

    class Meta:
        model = Job
        fields = [
            "field",
            "department",
            "level",
            "employment_type",
            "work_mode",
            "location",
            "salary_min",
            "salary_max",
        ]
