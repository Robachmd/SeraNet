from django.urls import path

from . import views

urlpatterns = [
    path("", views.JobListAPIView.as_view(), name="api_job_list"),
    path("<int:pk>/", views.JobDetailAPIView.as_view(), name="api_job_detail"),
    path("fields/", views.FieldListAPIView.as_view(), name="api_field_list"),
    path(
        "fields/<slug:field_slug>/departments/",
        views.DepartmentsByFieldAPIView.as_view(),
        name="api_departments_by_field",
    ),
    path("create/", views.JobCreateAPIView.as_view(), name="api_job_create"),
    path(
        "recommendations/",
        views.JobRecommendationsAPIView.as_view(),
        name="api_recommendations",
    ),
]
