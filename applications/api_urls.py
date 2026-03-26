from django.urls import path

from . import views

urlpatterns = [
    path("apply/<int:job_id>/", views.ApplyAPIView.as_view(), name="api_apply"),
    path("", views.MyApplicationsAPIView.as_view(), name="api_my_applications"),
    path(
        "<int:pk>/status/",
        views.ApplicationStatusUpdateAPIView.as_view(),
        name="api_application_status",
    ),
    path("save/<int:job_id>/", views.ToggleSaveJobAPIView.as_view(), name="api_toggle_save"),
    path("saved/", views.SavedJobsAPIView.as_view(), name="api_saved_jobs"),
    path(
        "job/<int:job_id>/applicants/",
        views.JobApplicationsAPIView.as_view(),
        name="api_job_applicants",
    ),
]
