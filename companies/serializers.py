from rest_framework import serializers

from .models import Company


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = (
            "id",
            "name",
            "slug",
            "email",
            "website",
            "description",
            "logo",
            "is_verified",
            "created_at",
        )
        read_only_fields = ("id", "slug", "is_verified", "created_at")


class CompanyCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = ("name", "email", "website", "description", "logo")

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        return super().create(validated_data)
