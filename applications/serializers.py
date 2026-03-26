from rest_framework import serializers

from .models import Application, SavedJob
from jobs.serializers import JobListSerializer


class ApplicationSerializer(serializers.ModelSerializer):
    job = JobListSerializer(read_only=True)

    class Meta:
        model = Application
        fields = ("id", "job", "status", "cover_letter", "created_at")
        read_only_fields = ("id", "status", "created_at")


class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ("cover_letter",)

    def validate(self, data):
        user = self.context["request"].user
        job = self.context["job"]
        if Application.objects.filter(user=user, job=job).exists():
            raise serializers.ValidationError("You have already applied to this job.")
        if not job.is_active:
            raise serializers.ValidationError("This job is no longer accepting applications.")
        return data

    def create(self, validated_data):
        validated_data["user"] = self.context["request"].user
        validated_data["job"] = self.context["job"]
        return super().create(validated_data)


class ApplicationStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ("status",)


class SavedJobSerializer(serializers.ModelSerializer):
    job = JobListSerializer(read_only=True)

    class Meta:
        model = SavedJob
        fields = ("id", "job", "created_at")
