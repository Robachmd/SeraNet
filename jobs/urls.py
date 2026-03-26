from django.urls import path

from . import views

urlpatterns = [
    path("", views.home_view, name="home"),
    path("jobs/", views.job_list_view, name="job_list"),
    path("jobs/<int:pk>/", views.job_detail_view, name="job_detail"),
    path("jobs/create/", views.create_job_view, name="job_create"),
    path("fields/<slug:field_slug>/", views.jobs_by_field_view, name="jobs_by_field"),
    path(
        "fields/<slug:field_slug>/<slug:dept_slug>/",
        views.jobs_by_department_view,
        name="jobs_by_department",
    ),
]
