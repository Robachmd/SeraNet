from django.urls import path

from . import views

urlpatterns = [
    path("dashboard/", views.company_dashboard_view, name="company_dashboard"),
    path("create/", views.company_create_view, name="company_create"),
    path("edit/", views.company_edit_view, name="company_edit"),
    path("<slug:slug>/", views.company_detail_view, name="company_detail"),
]
