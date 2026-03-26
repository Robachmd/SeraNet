from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions import IsJobSeeker, IsCompanyUser
from jobs.models import Job
from .models import Application, SavedJob
from .serializers import (
    ApplicationSerializer,
    ApplicationCreateSerializer,
    ApplicationStatusSerializer,
    SavedJobSerializer,
)


# ──── API Views ────


class ApplyAPIView(generics.CreateAPIView):
    serializer_class = ApplicationCreateSerializer
    permission_classes = (permissions.IsAuthenticated, IsJobSeeker)

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx["job"] = get_object_or_404(Job, pk=self.kwargs["job_id"])
        return ctx


class MyApplicationsAPIView(generics.ListAPIView):
    serializer_class = ApplicationSerializer
    permission_classes = (permissions.IsAuthenticated, IsJobSeeker)

    def get_queryset(self):
        return (
            Application.objects.filter(user=self.request.user)
            .select_related("job", "job__company", "job__field", "job__department")
        )


class ApplicationStatusUpdateAPIView(generics.UpdateAPIView):
    serializer_class = ApplicationStatusSerializer
    permission_classes = (permissions.IsAuthenticated, IsCompanyUser)
    http_method_names = ["patch"]

    def get_queryset(self):
        return Application.objects.filter(job__company__user=self.request.user)


class ToggleSaveJobAPIView(APIView):
    permission_classes = (permissions.IsAuthenticated, IsJobSeeker)

    def post(self, request, job_id):
        job = get_object_or_404(Job, pk=job_id)
        saved, created = SavedJob.objects.get_or_create(user=request.user, job=job)
        if not created:
            saved.delete()
            return Response({"saved": False}, status=status.HTTP_200_OK)
        return Response({"saved": True}, status=status.HTTP_201_CREATED)


class SavedJobsAPIView(generics.ListAPIView):
    serializer_class = SavedJobSerializer
    permission_classes = (permissions.IsAuthenticated, IsJobSeeker)

    def get_queryset(self):
        return (
            SavedJob.objects.filter(user=self.request.user)
            .select_related("job", "job__company", "job__field", "job__department")
        )


class JobApplicationsAPIView(generics.ListAPIView):
    """Company views applicants for a specific job."""

    serializer_class = ApplicationSerializer
    permission_classes = (permissions.IsAuthenticated, IsCompanyUser)

    def get_queryset(self):
        return (
            Application.objects.filter(
                job_id=self.kwargs["job_id"],
                job__company__user=self.request.user,
            )
            .select_related("user", "job", "job__company")
        )


# ──── Template Views ────


@login_required
def my_applications_view(request):
    applications = (
        Application.objects.filter(user=request.user)
        .select_related("job", "job__company")
    )
    return render(
        request, "applications/my_applications.html", {"applications": applications}
    )


@login_required
def apply_view(request, job_id):
    if request.user.role != "job_seeker":
        messages.error(request, "Only job seekers can apply.")
        return redirect("job_detail", pk=job_id)
    job = get_object_or_404(Job, pk=job_id, is_active=True)
    if Application.objects.filter(user=request.user, job=job).exists():
        messages.info(request, "You have already applied to this job.")
        return redirect("job_detail", pk=job_id)
    cover_letter = request.POST.get("cover_letter", "")
    Application.objects.create(user=request.user, job=job, cover_letter=cover_letter)
    messages.success(request, f"Applied to {job.title}!")
    return redirect("my_applications")


@login_required
def toggle_save_view(request, job_id):
    job = get_object_or_404(Job, pk=job_id)
    saved = SavedJob.objects.filter(user=request.user, job=job)
    if saved.exists():
        saved.delete()
        messages.info(request, "Job unsaved.")
    else:
        SavedJob.objects.create(user=request.user, job=job)
        messages.success(request, "Job saved!")
    return redirect("job_detail", pk=job_id)


@login_required
def job_applicants_view(request, job_id):
    """Company views applicants for one of their jobs."""
    if request.user.role != "company":
        return redirect("home")
    job = get_object_or_404(Job, pk=job_id, company__user=request.user)
    applicants = (
        Application.objects.filter(job=job)
        .select_related("user", "user__profile")
        .order_by("-created_at")
    )
    if request.method == "POST":
        app_id = request.POST.get("application_id")
        new_status = request.POST.get("status")
        if app_id and new_status:
            app = get_object_or_404(Application, pk=app_id, job=job)
            app.status = new_status
            app.save()
            messages.success(request, f"Application status updated to {new_status}.")
    return render(
        request,
        "applications/job_applicants.html",
        {"job": job, "applicants": applicants},
    )
