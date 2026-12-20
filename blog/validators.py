from django.conf import settings
from django.core.exceptions import ValidationError


def validate_image_size(file):
    limit = getattr(settings, "MAX_UPLOAD_SIZE", 5 * 1024 * 1024)
    if file.size > limit:
        raise ValidationError(f"ไฟล์ใหญ่เกิน {limit // (1024 * 1024)} MB")
