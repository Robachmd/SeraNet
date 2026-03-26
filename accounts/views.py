import json

from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Profile, Employment, Education, PortfolioItem
from .serializers import RegisterSerializer, LoginSerializer, ProfileSerializer
from .forms import (
    RegistrationForm,
    LoginForm,
    PersonalInfoForm,
    BioForm,
    SkillsForm,
    LinksForm,
    CVForm,
    EmploymentForm,
    EducationForm,
    PortfolioItemForm,
)


# ──── API Views ────


class RegisterAPIView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = (permissions.AllowAny,)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": {"email": user.email, "role": user.role},
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
            },
            status=status.HTTP_201_CREATED,
        )


class LoginAPIView(generics.GenericAPIView):
    serializer_class = LoginSerializer
    permission_classes = (permissions.AllowAny,)

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        refresh = RefreshToken.for_user(user)
        return Response(
            {
                "user": {"email": user.email, "role": user.role},
                "tokens": {
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                },
            }
        )


class ProfileAPIView(generics.RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def get_object(self):
        return Profile.objects.select_related("user").get(user=self.request.user)


# ──── Template Views ────


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Account created successfully!")
            if user.role == "company":
                return redirect("company_dashboard")
            return redirect("seeker_dashboard")
    else:
        form = RegistrationForm()
    return render(request, "accounts/register.html", {"form": form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect("home")
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password"],
            )
            if user:
                login(request, user)
                next_url = request.GET.get("next", "/")
                return redirect(next_url)
            else:
                messages.error(request, "Invalid email or password.")
    else:
        form = LoginForm()
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("home")


@login_required
def seeker_dashboard_view(request):
    user = request.user
    profile = user.profile
    strength_pct, strength_missing = profile.profile_strength()
    applications = user.applications.select_related(
        "job", "job__company"
    ).order_by("-created_at")[:5]
    saved = user.saved_jobs.select_related(
        "job", "job__company"
    ).order_by("-created_at")[:5]
    employments = user.employments.all()
    educations = user.educations.all()
    portfolio = user.portfolio_items.all()

    personal_form = PersonalInfoForm(instance=profile)
    bio_form = BioForm(instance=profile)
    skills_form = SkillsForm(instance=profile)
    links_form = LinksForm(instance=profile)
    cv_form = CVForm(instance=profile)
    employment_form = EmploymentForm()
    education_form = EducationForm()
    portfolio_form = PortfolioItemForm()

    return render(request, "accounts/dashboard.html", {
        "profile": profile,
        "strength_pct": strength_pct,
        "strength_missing": strength_missing,
        "applications": applications,
        "saved_jobs": saved,
        "employments": employments,
        "educations": educations,
        "portfolio_items": portfolio,
        "personal_form": personal_form,
        "bio_form": bio_form,
        "skills_form": skills_form,
        "links_form": links_form,
        "cv_form": cv_form,
        "employment_form": employment_form,
        "education_form": education_form,
        "portfolio_form": portfolio_form,
    })


# ──── AJAX Section Saves ────

def _ajax_or_redirect(request, success_msg):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        profile = request.user.profile
        pct, missing = profile.profile_strength()
        return JsonResponse({"ok": True, "message": success_msg, "strength_pct": pct, "strength_missing": missing})
    messages.success(request, success_msg)
    return redirect("seeker_dashboard")


def _ajax_error(request, form):
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"ok": False, "errors": form.errors}, status=400)
    messages.error(request, "Please fix the errors below.")
    return redirect("seeker_dashboard")


@login_required
@require_POST
def save_personal_info(request):
    form = PersonalInfoForm(request.POST, request.FILES, instance=request.user.profile)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "Personal info updated.")
    return _ajax_error(request, form)


@login_required
@require_POST
def save_bio(request):
    form = BioForm(request.POST, instance=request.user.profile)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "Bio updated.")
    return _ajax_error(request, form)


@login_required
@require_POST
def save_skills(request):
    form = SkillsForm(request.POST, instance=request.user.profile)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "Skills updated.")
    return _ajax_error(request, form)


@login_required
@require_POST
def save_links(request):
    form = LinksForm(request.POST, instance=request.user.profile)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "Links updated.")
    return _ajax_error(request, form)


@login_required
@require_POST
def save_cv(request):
    form = CVForm(request.POST, request.FILES, instance=request.user.profile)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "CV uploaded.")
    return _ajax_error(request, form)


@login_required
@require_POST
def upload_photo(request):
    profile = request.user.profile
    if "photo" in request.FILES:
        profile.photo = request.FILES["photo"]
        profile.save()
        url = profile.photo.url if profile.photo else ""
        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            pct, missing = profile.profile_strength()
            return JsonResponse({"ok": True, "photo_url": url, "strength_pct": pct})
    return redirect("seeker_dashboard")


# ──── Employment CRUD ────

@login_required
@require_POST
def add_employment(request):
    form = EmploymentForm(request.POST)
    if form.is_valid():
        emp = form.save(commit=False)
        emp.user = request.user
        emp.order = request.user.employments.count()
        emp.save()
        return _ajax_or_redirect(request, "Employment added.")
    return _ajax_error(request, form)


@login_required
@require_POST
def edit_employment(request, pk):
    emp = get_object_or_404(Employment, pk=pk, user=request.user)
    form = EmploymentForm(request.POST, instance=emp)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "Employment updated.")
    return _ajax_error(request, form)


@login_required
@require_POST
def delete_employment(request, pk):
    emp = get_object_or_404(Employment, pk=pk, user=request.user)
    emp.delete()
    return _ajax_or_redirect(request, "Employment removed.")


# ──── Education CRUD ────

@login_required
@require_POST
def add_education(request):
    form = EducationForm(request.POST)
    if form.is_valid():
        edu = form.save(commit=False)
        edu.user = request.user
        edu.order = request.user.educations.count()
        edu.save()
        return _ajax_or_redirect(request, "Education added.")
    return _ajax_error(request, form)


@login_required
@require_POST
def edit_education(request, pk):
    edu = get_object_or_404(Education, pk=pk, user=request.user)
    form = EducationForm(request.POST, instance=edu)
    if form.is_valid():
        form.save()
        return _ajax_or_redirect(request, "Education updated.")
    return _ajax_error(request, form)


@login_required
@require_POST
def delete_education(request, pk):
    edu = get_object_or_404(Education, pk=pk, user=request.user)
    edu.delete()
    return _ajax_or_redirect(request, "Education removed.")


# ──── Portfolio CRUD ────

@login_required
@require_POST
def add_portfolio(request):
    form = PortfolioItemForm(request.POST, request.FILES)
    if form.is_valid():
        item = form.save(commit=False)
        item.user = request.user
        item.order = request.user.portfolio_items.count()
        item.save()
        return _ajax_or_redirect(request, "Portfolio item added.")
    return _ajax_error(request, form)


@login_required
@require_POST
def delete_portfolio(request, pk):
    item = get_object_or_404(PortfolioItem, pk=pk, user=request.user)
    item.delete()
    return _ajax_or_redirect(request, "Portfolio item removed.")


# ──── Reorder (drag-and-drop) ────

@login_required
@require_POST
def reorder_items(request):
    """Generic reorder for skills, employments, educations, portfolio."""
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"ok": False}, status=400)

    item_type = data.get("type")
    order_list = data.get("order", [])

    model_map = {
        "employment": Employment,
        "education": Education,
        "portfolio": PortfolioItem,
    }

    if item_type == "skills":
        request.user.profile.skills = ",".join(order_list)
        request.user.profile.save(update_fields=["skills"])
        return JsonResponse({"ok": True})

    model = model_map.get(item_type)
    if not model:
        return JsonResponse({"ok": False, "error": "Invalid type"}, status=400)

    for idx, pk in enumerate(order_list):
        model.objects.filter(pk=pk, user=request.user).update(order=idx)

    return JsonResponse({"ok": True})


# Keep the old profile_edit_view as a redirect
@login_required
def profile_edit_view(request):
    return redirect("seeker_dashboard")
