from django.core.management.base import BaseCommand
from django.utils import timezone

from jobs.models import Job


class Command(BaseCommand):
    help = "Deactivate jobs whose expiry date has passed"

    def handle(self, *args, **options):
        expired = Job.objects.filter(is_active=True, expires_at__lt=timezone.now())
        count = expired.update(is_active=False)
        self.stdout.write(self.style.SUCCESS(f"Expired {count} job(s)."))
