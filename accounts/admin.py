from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import CustomUser, Profile, Employment, Education, PortfolioItem


class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False


@admin.register(CustomUser)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ("email", "role", "is_active", "is_staff", "date_joined")
    list_filter = ("role", "is_active", "is_staff")
    search_fields = ("email",)
    ordering = ("-date_joined",)
    inlines = (ProfileInline,)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Role", {"fields": ("role",)}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (None, {"classes": ("wide",), "fields": ("email", "role", "password1", "password2")}),
    )


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "full_name", "headline", "experience_level", "location")
    search_fields = ("user__email", "full_name", "headline")
    list_filter = ("experience_level",)


@admin.register(Employment)
class EmploymentAdmin(admin.ModelAdmin):
    list_display = ("user", "company_name", "role", "start_date", "end_date", "is_current")
    search_fields = ("user__email", "company_name", "role")


@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display = ("user", "institution", "degree", "field_of_study", "graduation_year")
    search_fields = ("user__email", "institution", "degree")


@admin.register(PortfolioItem)
class PortfolioItemAdmin(admin.ModelAdmin):
    list_display = ("user", "title", "item_type", "created_at")
    search_fields = ("user__email", "title")
    list_filter = ("item_type",)
