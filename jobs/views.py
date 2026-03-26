from django.db.models import Count, Q
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from rest_framework import generics, permissions

from core.permissions import IsCompanyUser, IsJobSeeker
from .models import Field, Department, Job
from .serializers import (
    FieldSerializer,
    DepartmentSerializer,
    JobListSerializer,
    JobDetailSerializer,
    JobCreateSerializer,
)
from .filters import JobFilter
from .recommendations import get_recommended_jobs


ACTIVE_JOBS_Q = Q(jobs__is_active=True, jobs__expires_at__gt=timezone.now())


# ──── API Views ────


class FieldListAPIView(generics.ListAPIView):
    serializer_class = FieldSerializer
    permission_classes = (permissions.AllowAny,)
    pagination_class = None

    def get_queryset(self):
        return Field.objects.annotate(job_count=Count("jobs", filter=ACTIVE_JOBS_Q))


class DepartmentsByFieldAPIView(generics.ListAPIView):
    serializer_class = DepartmentSerializer
    permission_classes = (permissions.AllowAny,)
    pagination_class = None

    def get_queryset(self):
        return Department.objects.filter(
            field__slug=self.kwargs["field_slug"]
        ).annotate(job_count=Count("jobs", filter=ACTIVE_JOBS_Q))


class JobListAPIView(generics.ListAPIView):
    serializer_class = JobListSerializer
    permission_classes = (permissions.AllowAny,)
    filterset_class = JobFilter
    search_fields = ("title", "description", "location")
    ordering_fields = ("created_at", "salary_min")

    def get_queryset(self):
        return (
            Job.objects.filter(is_active=True, expires_at__gt=timezone.now())
            .select_related("field", "department", "company")
        )


class JobDetailAPIView(generics.RetrieveAPIView):
    serializer_class = JobDetailSerializer
    permission_classes = (permissions.AllowAny,)

    def get_queryset(self):
        return Job.objects.select_related("field", "department", "company").annotate(
            application_count=Count("applications")
        )


class JobCreateAPIView(generics.CreateAPIView):
    serializer_class = JobCreateSerializer
    permission_classes = (permissions.IsAuthenticated, IsCompanyUser)


class JobRecommendationsAPIView(generics.ListAPIView):
    serializer_class = JobListSerializer
    permission_classes = (permissions.IsAuthenticated, IsJobSeeker)
    pagination_class = None

    def get_queryset(self):
        return get_recommended_jobs(self.request.user)


# ──── Template Views ────


def home_view(request):
    fields = Field.objects.annotate(job_count=Count("jobs", filter=ACTIVE_JOBS_Q))
    recent_jobs = (
        Job.objects.filter(is_active=True, expires_at__gt=timezone.now())
        .select_related("field", "department", "company")[:6]
    )
    return render(request, "home.html", {"fields": fields, "recent_jobs": recent_jobs})


def jobs_by_field_view(request, field_slug):
    field = get_object_or_404(Field, slug=field_slug)
    departments = field.departments.annotate(
        job_count=Count("jobs", filter=ACTIVE_JOBS_Q)
    )
    return render(
        request, "jobs/by_field.html", {"field": field, "departments": departments}
    )


def jobs_by_department_view(request, field_slug, dept_slug):
    field = get_object_or_404(Field, slug=field_slug)
    department = get_object_or_404(Department, slug=dept_slug, field=field)
    jobs = (
        Job.objects.filter(
            department=department, is_active=True, expires_at__gt=timezone.now()
        )
        .select_related("company")
        .order_by("-created_at")
    )
    return render(
        request,
        "jobs/by_department.html",
        {"field": field, "department": department, "jobs": jobs},
    )


def job_list_view(request):
    jobs_qs = (
        Job.objects.filter(is_active=True, expires_at__gt=timezone.now())
        .select_related("field", "department", "company")
    )
    f = JobFilter(request.GET, queryset=jobs_qs)
    filtered_qs = f.qs
    search = request.GET.get("q", "")
    if search:
        filtered_qs = filtered_qs.filter(
            Q(title__icontains=search) | Q(description__icontains=search)
        )
    fields = Field.objects.all()
    return render(
        request,
        "jobs/list.html",
        {"filter": f, "jobs": filtered_qs, "fields": fields, "search": search},
    )


def job_detail_view(request, pk):
    job = get_object_or_404(
        Job.objects.select_related("field", "department", "company"), pk=pk
    )
    has_applied = False
    has_saved = False
    if request.user.is_authenticated and request.user.role == "job_seeker":
        has_applied = request.user.applications.filter(job=job).exists()
        has_saved = request.user.saved_jobs.filter(job=job).exists()
    return render(
        request,
        "jobs/detail.html",
        {"job": job, "has_applied": has_applied, "has_saved": has_saved},
    )


FEATURED_JOB_PRICE_ETB = 500


@login_required
def create_job_view(request):
    from .forms import JobForm

    if request.user.role != "company":
        return redirect("home")
    company = getattr(request.user, "company", None)
    if not company:
        return redirect("company_create")
    if request.method == "POST":
        form = JobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.company = company
            job.save()
            if job.is_featured:
                messages.success(
                    request,
                    "Job posted! Your featured listing will be activated once payment is verified.",
                )
            else:
                messages.success(request, "Job posted successfully!")
            return redirect("company_dashboard")
    else:
        form = JobForm()
    return render(
        request,
        "companies/create_job.html",
        {"form": form, "featured_price": FEATURED_JOB_PRICE_ETB},
    )
