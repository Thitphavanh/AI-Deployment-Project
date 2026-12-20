"""WSGI สำหรับ Apache2 + mod_wsgi — ใช้ค่าตั้ง production เสมอ"""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.prod")

application = get_wsgi_application()
