from django.db.models import Q, Case, When, IntegerField, Value
from django.utils import timezone


def get_recommended_jobs(user, limit=10):
    """Return jobs matching user's skills and experience level."""
    from .models import Job

    profile = getattr(user, "profile", None)
    if not profile:
        return Job.objects.none()

    skills = profile.get_skills_list()
    experience = profile.experience_level

    base_qs = Job.objects.filter(is_active=True, expires_at__gt=timezone.now())

    if not skills and not experience:
        return base_qs.select_related("field", "department", "company")[:limit]

    skill_q = Q()
    for skill in skills:
        skill_q |= Q(title__icontains=skill) | Q(description__icontains=skill)

    level_q = Q(level=experience) if experience else Q()

    return (
        base_qs.annotate(
            relevance=Case(
                When(skill_q & level_q, then=Value(3)),
                When(skill_q, then=Value(2)),
                When(level_q, then=Value(1)),
                default=Value(0),
                output_field=IntegerField(),
            )
        )
        .filter(Q(relevance__gt=0))
        .select_related("field", "department", "company")
        .order_by("-relevance", "-created_at")[:limit]
    )
