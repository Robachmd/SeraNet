import os

from django.core.exceptions import ValidationError


def validate_cv_file(value):
    ext = os.path.splitext(value.name)[1].lower()
    allowed = [".pdf", ".doc", ".docx"]
    if ext not in allowed:
        raise ValidationError(
            f"Unsupported file type '{ext}'. Allowed types: {', '.join(allowed)}"
        )
    max_size = 5 * 1024 * 1024  # 5 MB
    if value.size > max_size:
        raise ValidationError("File size must not exceed 5 MB.")
