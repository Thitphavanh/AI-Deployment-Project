"""ค่าตั้งสำหรับเซิร์ฟเวอร์จริง (Apache2 + mod_wsgi ใช้ไฟล์นี้ผ่าน config/wsgi.py)"""
import os

from django.core.exceptions import ImproperlyConfigured

from .base import *  # noqa: F401,F403
from .base import env_bool

DEBUG = env_bool("DJANGO_DEBUG", False)

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY or SECRET_KEY.startswith(("django-insecure", "change-me")):
    raise ImproperlyConfigured("ตั้ง DJANGO_SECRET_KEY ใน .env ก่อน (ดู .env.example)")

# ไฟล์ static มีชื่อแบบมี hash ต่อท้าย (ต้องรัน collectstatic ด้วย settings นี้ ไม่อย่างนั้นทุกหน้าขึ้น 500)
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"},
}

# ===== HTTPS — เปิดผ่าน .env หลังติด SSL (ข้อ 14 ในคู่มือ) =====
SESSION_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", False)
CSRF_COOKIE_SECURE = env_bool("DJANGO_SECURE_COOKIES", False)
SECURE_SSL_REDIRECT = env_bool("DJANGO_SECURE_SSL_REDIRECT", False)
SECURE_HSTS_SECONDS = int(os.environ.get("DJANGO_HSTS_SECONDS", "0") or 0)

SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "same-origin"

# error ไปที่ Apache error log (/var/log/apache2/test-ai-deployment_error.log)
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "root": {"handlers": ["console"], "level": "WARNING"},
    "loggers": {
        "django": {"handlers": ["console"], "level": "WARNING", "propagate": False},
    },
}
