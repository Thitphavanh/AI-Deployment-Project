import uuid

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.html import strip_tags
from django.utils.text import Truncator, slugify

from .validators import validate_image_size


def unique_slug(instance, value, field="slug"):
    """สร้าง slug ภาษาอังกฤษที่ไม่ซ้ำ ชื่อภาษาไทยล้วนจะได้ slug แบบสุ่มสั้นๆ แทน"""
    base = slugify(value)[:60].strip("-") or f"post-{uuid.uuid4().hex[:8]}"
    slug, n = base, 2
    model = type(instance)
    while model.objects.filter(**{field: slug}).exclude(pk=instance.pk).exists():
        slug = f"{base}-{n}"
        n += 1
    return slug


class Category(models.Model):
    name = models.CharField("ชื่อหมวด", max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True,
                            help_text="เว้นว่างได้ ระบบสร้างให้จากชื่อ (ภาษาอังกฤษ)")
    description = models.CharField("คำอธิบาย", max_length=200, blank=True)

    class Meta:
        verbose_name = "หมวดหมู่"
        verbose_name_plural = "หมวดหมู่"
        ordering = ["name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.name)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return f"{reverse('blog:post_list')}?category={self.slug}"


class PublishedQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status=Post.Status.PUBLISHED, published_at__lte=timezone.now())


class Post(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "ฉบับร่าง"
        PUBLISHED = "published", "เผยแพร่"

    title = models.CharField("หัวข้อ", max_length=200)
    slug = models.SlugField(max_length=80, unique=True, blank=True,
                            help_text="ส่วนท้ายของ URL เว้นว่างได้ ระบบสร้างให้")
    category = models.ForeignKey(Category, verbose_name="หมวดหมู่", on_delete=models.SET_NULL,
                                 null=True, blank=True, related_name="posts")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, verbose_name="ผู้เขียน",
                               on_delete=models.PROTECT, related_name="posts")
    excerpt = models.TextField("สรุปสั้น", max_length=300, blank=True,
                               help_text="เว้นว่างได้ ระบบตัดจากเนื้อหาให้")
    content = models.TextField("เนื้อหา")
    thumbnail = models.ImageField("รูปปก", upload_to="thumbnails/%Y/%m/", blank=True,
                                  validators=[validate_image_size])
    status = models.CharField("สถานะ", max_length=10, choices=Status.choices, default=Status.DRAFT)
    is_featured = models.BooleanField("บทความแนะนำ", default=False)
    series = models.CharField("ชุดบทความ", max_length=120, blank=True, db_index=True,
                              help_text="บทความที่เป็นตอนต่อกัน ใส่ชื่อชุดเดียวกันทุกตอน")
    series_order = models.PositiveSmallIntegerField("ลำดับในชุด", default=0)
    published_at = models.DateTimeField("วันที่เผยแพร่", default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = PublishedQuerySet.as_manager()

    class Meta:
        verbose_name = "บทความ"
        verbose_name_plural = "บทความ"
        ordering = ["-published_at"]
        indexes = [models.Index(fields=["status", "-published_at"])]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = unique_slug(self, self.title)
        if not self.excerpt:
            self.excerpt = Truncator(strip_tags(self.content)).chars(200)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("blog:post_detail", args=[self.slug])

    @property
    def reading_minutes(self):
        words = len(strip_tags(self.content)) // 5  # ภาษาไทยไม่มีเว้นวรรคชัด ประมาณจากจำนวนตัวอักษร
        return max(1, round(words / 200))
