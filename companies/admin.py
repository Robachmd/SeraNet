from django.contrib import admin

from .models import Company


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "is_verified", "created_at")
    list_filter = ("is_verified",)
    search_fields = ("name", "email")
    prepopulated_fields = {"slug": ("name",)}
    actions = ["verify_companies"]

    @admin.action(description="Verify selected companies")
    def verify_companies(self, request, queryset):
        updated = queryset.update(is_verified=True)
        self.message_user(request, f"{updated} company(ies) verified.")
