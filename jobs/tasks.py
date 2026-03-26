from celery import shared_task
from django.utils import timezone


@shared_task
def expire_old_jobs():
    """Deactivate jobs whose expires_at has passed."""
    from .models import Job

    expired = Job.objects.filter(is_active=True, expires_at__lt=timezone.now())
    count = expired.update(is_active=False)
    return f"Expired {count} job(s)."
