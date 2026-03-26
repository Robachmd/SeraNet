import os

from celery import Celery
from celery.schedules import crontab

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("seranet")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()

app.conf.beat_schedule = {
    "expire-old-jobs-daily": {
        "task": "jobs.tasks.expire_old_jobs",
        "schedule": crontab(hour=0, minute=0),
    },
}
