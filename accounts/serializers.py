from django.contrib.auth import authenticate
from rest_framework import serializers

from .models import CustomUser, Profile


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = CustomUser
        fields = ("email", "password", "password_confirm", "role")

    def validate(self, data):
        if data["password"] != data["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Passwords do not match."})
        if data.get("role") == CustomUser.Role.ADMIN:
            raise serializers.ValidationError({"role": "Cannot register as admin."})
        return data

    def create(self, validated_data):
        validated_data.pop("password_confirm")
        return CustomUser.objects.create_user(**validated_data)


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField()

    def validate(self, data):
        user = authenticate(email=data["email"], password=data["password"])
        if not user:
            raise serializers.ValidationError("Invalid email or password.")
        if not user.is_active:
            raise serializers.ValidationError("Account is disabled.")
        data["user"] = user
        return data


class ProfileSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(source="user.email", read_only=True)
    role = serializers.CharField(source="user.role", read_only=True)

    class Meta:
        model = Profile
        fields = (
            "email",
            "role",
            "full_name",
            "headline",
            "photo",
            "location",
            "skills",
            "cv",
            "experience_level",
            "phone",
            "bio",
            "languages",
            "github_url",
            "linkedin_url",
            "portfolio_url",
        )

    def validate_cv(self, value):
        if value and value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError("CV file must not exceed 5 MB.")
        return value


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = CustomUser
        fields = ("id", "email", "role", "date_joined")
        read_only_fields = fields
