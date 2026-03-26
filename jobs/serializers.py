from rest_framework import serializers

from .models import Field, Department, Job
from companies.serializers import CompanySerializer


class FieldSerializer(serializers.ModelSerializer):
    job_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Field
        fields = ("id", "name", "slug", "icon", "job_count")


class DepartmentSerializer(serializers.ModelSerializer):
    field_name = serializers.CharField(source="field.name", read_only=True)
    job_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Department
        fields = ("id", "name", "slug", "field", "field_name", "job_count")


class JobListSerializer(serializers.ModelSerializer):
    field_name = serializers.CharField(source="field.name", read_only=True)
    department_name = serializers.CharField(source="department.name", read_only=True)
    company_name = serializers.CharField(source="company.name", read_only=True)
    company_slug = serializers.CharField(source="company.slug", read_only=True)
    salary_display = serializers.CharField(read_only=True)

    class Meta:
        model = Job
        fields = (
            "id",
            "title",
            "slug",
            "field_name",
            "department_name",
            "company_name",
            "company_slug",
            "level",
            "employment_type",
            "work_mode",
            "salary_display",
            "location",
            "is_verified",
            "is_featured",
            "created_at",
        )


class JobDetailSerializer(serializers.ModelSerializer):
    field = FieldSerializer(read_only=True)
    department = DepartmentSerializer(read_only=True)
    company = CompanySerializer(read_only=True)
    salary_display = serializers.CharField(read_only=True)
    application_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Job
        fields = (
            "id",
            "title",
            "slug",
            "field",
            "department",
            "company",
            "level",
            "employment_type",
            "work_mode",
            "salary_visible",
            "salary_min",
            "salary_max",
            "salary_type",
            "salary_display",
            "location",
            "description",
            "requirements",
            "is_verified",
            "is_featured",
            "is_active",
            "expires_at",
            "created_at",
            "application_count",
        )


class JobCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = (
            "title",
            "field",
            "department",
            "level",
            "employment_type",
            "work_mode",
            "salary_visible",
            "salary_min",
            "salary_max",
            "salary_type",
            "location",
            "description",
            "requirements",
            "is_featured",
            "featured_payment_method",
            "featured_payment_ref",
            "expires_at",
        )

    def validate(self, data):
        if data.get("salary_min") and data.get("salary_max"):
            if data["salary_min"] > data["salary_max"]:
                raise serializers.ValidationError(
                    {"salary_min": "Minimum salary cannot exceed maximum salary."}
                )
        dept = data.get("department")
        field = data.get("field")
        if dept and field and dept.field != field:
            raise serializers.ValidationError(
                {"department": "Department does not belong to the selected field."}
            )
        return data

    def create(self, validated_data):
        validated_data["company"] = self.context["request"].user.company
        return super().create(validated_data)
