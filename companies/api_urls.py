from django.urls import path

from . import views

urlpatterns = [
    path("register/", views.CompanyRegisterAPIView.as_view(), name="api_company_register"),
    path("profile/", views.CompanyProfileAPIView.as_view(), name="api_company_profile"),
    path("jobs/", views.CompanyJobListAPIView.as_view(), name="api_company_jobs"),
    path("<slug:slug>/", views.CompanyDetailAPIView.as_view(), name="api_company_detail"),
]
