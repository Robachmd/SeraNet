from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    # Template views
    path("", include("jobs.urls")),
    path("accounts/", include("accounts.urls")),
    path("companies/", include("companies.urls")),
    path("applications/", include("applications.urls")),
    # API endpoints
    path("api/auth/", include("accounts.api_urls")),
    path("api/jobs/", include("jobs.api_urls")),
    path("api/company/", include("companies.api_urls")),
    path("api/applications/", include("applications.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
