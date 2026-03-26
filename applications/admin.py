from django.contrib import admin

from .models import Application, SavedJob


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("user", "job", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("user__email", "job__title")
    raw_id_fields = ("user", "job")


@admin.register(SavedJob)
class SavedJobAdmin(admin.ModelAdmin):
    list_display = ("user", "job", "created_at")
    search_fields = ("user__email", "job__title")
    raw_id_fields = ("user", "job")
