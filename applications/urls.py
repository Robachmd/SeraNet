from django.urls import path

from . import views

urlpatterns = [
    path("", views.my_applications_view, name="my_applications"),
    path("apply/<int:job_id>/", views.apply_view, name="apply"),
    path("save/<int:job_id>/", views.toggle_save_view, name="toggle_save"),
    path("applicants/<int:job_id>/", views.job_applicants_view, name="job_applicants"),
]
