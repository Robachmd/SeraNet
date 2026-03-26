from django.contrib import admin
from django.utils import timezone

from .models import Field, Department, Job


class DepartmentInline(admin.TabularInline):
    model = Department
    extra = 1
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Field)
class FieldAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}
    inlines = (DepartmentInline,)


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name", "field", "slug")
    list_filter = ("field",)
    search_fields = ("name",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "company",
        "field",
        "department",
        "level",
        "employment_type",
        "location",
        "is_active",
        "is_verified",
        "is_featured",
        "featured_paid",
        "created_at",
    )
    list_filter = (
        "field", "level", "employment_type", "work_mode",
        "is_active", "is_verified", "is_featured", "featured_paid",
        "location",
    )
    search_fields = ("title", "company__name", "location")
    prepopulated_fields = {"slug": ("title",)}
    actions = ["verify_jobs", "expire_jobs", "approve_featured"]

    @admin.action(description="Verify selected jobs")
    def verify_jobs(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f"{updated} job(s) verified.")

    @admin.action(description="Expire selected jobs")
    def expire_jobs(self, request, queryset):
        updated = queryset.update(is_active=False, expires_at=timezone.now())
        self.message_user(request, f"{updated} job(s) expired.")

    @admin.action(description="Approve featured payment")
    def approve_featured(self, request, queryset):
        updated = queryset.filter(is_featured=True).update(featured_paid=True)
        self.message_user(request, f"{updated} featured job(s) approved.")
