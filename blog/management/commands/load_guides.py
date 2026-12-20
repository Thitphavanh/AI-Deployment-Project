"""นำบทความคู่มือจากไฟล์ Markdown ใน blog/content/ เข้าเว็บ

ใช้งาน:
    python manage.py load_guides --author <username>            # เพิ่มเฉพาะบทความที่ยังไม่มี
    python manage.py load_guides --author <username> --update   # อัปเดตเนื้อหาบทความที่มีอยู่แล้วด้วย

ไฟล์ .md แต่ละไฟล์ขึ้นต้นด้วย front matter:

    ---
    title: หัวข้อบทความ
    slug: url-ภาษาอังกฤษ
    category: deployment          (slug ของหมวด: deployment / server / ai / security)
    series: ชื่อชุดบทความ           (ไม่บังคับ)
    order: 1                      (ลำดับในชุด)
    excerpt: สรุปสั้น
    featured: true                (ไม่บังคับ)
    ---
    เนื้อหา Markdown ...
"""
from datetime import timedelta
from pathlib import Path

import markdown
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from blog.models import Category, Post

CONTENT_DIR = Path(__file__).resolve().parents[2] / "content"

CATEGORY_DEFAULTS = {
    "deployment": ("Deployment", "นำโปรเจกต์ขึ้นเซิร์ฟเวอร์จริง"),
    "server": ("Server", "ดูแลเครื่อง Linux ให้เสถียร"),
    "ai": ("AI", "โมเดล, API และระบบ AI ที่ใช้งานจริง"),
    "security": ("Security", "กุญแจ รหัสผ่าน และการป้องกันเครื่อง"),
}

REQUIRED = ("title", "slug", "category")


def parse_file(path):
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not text.startswith("---\n"):
        raise CommandError(f"{path.name}: ต้องขึ้นต้นด้วย front matter (---)")
    head, _, body = text[4:].partition("\n---\n")
    meta = {}
    for line in head.splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta[key.strip()] = value.strip()
    missing = [k for k in REQUIRED if not meta.get(k)]
    if missing:
        raise CommandError(f"{path.name}: ขาด {', '.join(missing)}")
    html = markdown.markdown(body.strip(), extensions=["extra", "sane_lists"], output_format="html")
    return meta, html


class Command(BaseCommand):
    help = "นำบทความคู่มือจาก blog/content/*.md เข้าเว็บ"

    def add_arguments(self, parser):
        parser.add_argument("--author", help="username ของผู้เขียน (ค่าเริ่มต้น: superuser คนแรก)")
        parser.add_argument("--update", action="store_true",
                            help="เขียนทับเนื้อหาบทความที่มีอยู่แล้ว (ค่าเริ่มต้น: ข้าม)")

    @transaction.atomic
    def handle(self, *args, **opts):
        User = get_user_model()
        if opts["author"]:
            try:
                author = User.objects.get(username=opts["author"])
            except User.DoesNotExist:
                raise CommandError(f"ไม่พบผู้ใช้ '{opts['author']}' — สร้างก่อนด้วย createsuperuser")
        else:
            author = User.objects.filter(is_superuser=True).order_by("pk").first()
            if not author:
                raise CommandError("ยังไม่มี superuser — รัน python manage.py createsuperuser ก่อน")

        files = sorted(CONTENT_DIR.glob("*.md"))
        if not files:
            raise CommandError(f"ไม่พบไฟล์ .md ใน {CONTENT_DIR}")

        now = timezone.now()
        created = updated = skipped = 0
        for idx, path in enumerate(files):
            meta, html = parse_file(path)
            cat_slug = meta["category"]
            name, desc = CATEGORY_DEFAULTS.get(cat_slug, (cat_slug.title(), ""))
            category, _ = Category.objects.get_or_create(
                slug=cat_slug, defaults={"name": name, "description": desc}
            )
            fields = {
                "title": meta["title"],
                "category": category,
                "excerpt": meta.get("excerpt", ""),
                "content": html,
                "series": meta.get("series", ""),
                "series_order": int(meta.get("order", 0) or 0),
                "is_featured": meta.get("featured", "").lower() == "true",
            }
            post = Post.objects.filter(slug=meta["slug"]).first()
            if post is None:
                Post.objects.create(
                    slug=meta["slug"], author=author, status=Post.Status.PUBLISHED,
                    # ไฟล์แรกใหม่สุด จะได้ขึ้นก่อนในหน้ารายการ
                    published_at=now - timedelta(minutes=idx), **fields,
                )
                created += 1
            elif opts["update"]:
                for key, value in fields.items():
                    setattr(post, key, value)
                post.save()
                updated += 1
            else:
                skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f"สร้างใหม่ {created} · อัปเดต {updated} · ข้าม {skipped} (จาก {len(files)} ไฟล์)"
        ))
        if skipped:
            self.stdout.write("ใส่ --update เพื่อเขียนทับเนื้อหาบทความที่มีอยู่แล้ว")
