from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.reverse import reverse


@api_view(["GET"])
@permission_classes([AllowAny])
def api_root(request):
    return Response({
        "auth": {
            "register": reverse("api_register", request=request),
            "login": reverse("api_login", request=request),
            "token_refresh": reverse("api_token_refresh", request=request),
            "profile": reverse("api_profile", request=request),
        },
        "jobs": {
            "list": reverse("api_job_list", request=request),
            "fields": reverse("api_field_list", request=request),
            "recommendations": reverse("api_recommendations", request=request),
            "create": reverse("api_job_create", request=request),
        },
        "company": {
            "register": reverse("api_company_register", request=request),
            "profile": reverse("api_company_profile", request=request),
            "jobs": reverse("api_company_jobs", request=request),
        },
        "applications": {
            "my_applications": reverse("api_my_applications", request=request),
            "saved": reverse("api_saved_jobs", request=request),
        },
    })


urlpatterns = [
    path("admin/", admin.site.urls),
    # Template views
    path("", include("jobs.urls")),
    path("accounts/", include("accounts.urls")),
    path("companies/", include("companies.urls")),
    path("applications/", include("applications.urls")),
    # API root
    path("api/", api_root, name="api_root"),
    # API endpoints
    path("api/auth/", include("accounts.api_urls")),
    path("api/jobs/", include("jobs.api_urls")),
    path("api/company/", include("companies.api_urls")),
    path("api/applications/", include("applications.api_urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
