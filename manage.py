#!/usr/bin/env python
"""คำสั่งจัดการ Django

ค่าเริ่มต้นใช้ config.settings.dev (สำหรับเครื่องเรา)
บนเซิร์ฟเวอร์ให้ตั้ง DJANGO_SETTINGS_MODULE=config.settings.prod (ดูข้อ 7 ในคู่มือ deploy)
"""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
