from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from rest_framework import generics, permissions, status
from rest_framework.response import Response

from core.permissions import IsCompanyUser
from .models import Company
from .serializers import CompanySerializer, CompanyCreateSerializer
from .forms import CompanyForm
from jobs.models import Job


# ──── API Views ────


class CompanyRegisterAPIView(generics.CreateAPIView):
    serializer_class = CompanyCreateSerializer
    permission_classes = (permissions.IsAuthenticated, IsCompanyUser)

    def create(self, request, *args, **kwargs):
        if hasattr(request.user, "company"):
            return Response(
                {"detail": "Company profile already exists."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().create(request, *args, **kwargs)


class CompanyProfileAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = CompanySerializer
    permission_classes = (permissions.IsAuthenticated, IsCompanyUser)

    def get_object(self):
        return get_object_or_404(Company, user=self.request.user)


class CompanyJobListAPIView(generics.ListAPIView):
    from jobs.serializers import JobListSerializer

    serializer_class = JobListSerializer
    permission_classes = (permissions.IsAuthenticated, IsCompanyUser)

    def get_queryset(self):
        return (
            Job.objects.filter(company__user=self.request.user)
            .select_related("field", "department", "company")
            .order_by("-created_at")
        )


class CompanyDetailAPIView(generics.RetrieveAPIView):
    serializer_class = CompanySerializer
    permission_classes = (permissions.AllowAny,)
    queryset = Company.objects.all()
    lookup_field = "slug"


# ──── Template Views ────


@login_required
def company_dashboard_view(request):
    if request.user.role != "company":
        return redirect("home")
    company = getattr(request.user, "company", None)
    if not company:
        return redirect("company_create")
    jobs = (
        Job.objects.filter(company=company)
        .select_related("field", "department")
        .order_by("-created_at")
    )
    return render(
        request, "companies/dashboard.html", {"company": company, "jobs": jobs}
    )


@login_required
def company_create_view(request):
    if request.user.role != "company":
        return redirect("home")
    if hasattr(request.user, "company"):
        return redirect("company_dashboard")
    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES)
        if form.is_valid():
            company = form.save(commit=False)
            company.user = request.user
            company.save()
            messages.success(request, "Company profile created!")
            return redirect("company_dashboard")
    else:
        form = CompanyForm()
    return render(request, "companies/create.html", {"form": form})


@login_required
def company_edit_view(request):
    company = get_object_or_404(Company, user=request.user)
    if request.method == "POST":
        form = CompanyForm(request.POST, request.FILES, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile updated!")
            return redirect("company_dashboard")
    else:
        form = CompanyForm(instance=company)
    return render(request, "companies/edit.html", {"form": form})


def company_detail_view(request, slug):
    company = get_object_or_404(Company, slug=slug)
    jobs = (
        company.jobs.filter(is_active=True)
        .select_related("field", "department")
        .order_by("-created_at")
    )
    return render(
        request, "companies/detail.html", {"company": company, "jobs": jobs}
    )
