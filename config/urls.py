from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from blog import views as blog_views

admin.site.site_header = "AI Deployment · ระบบหลังบ้าน"
admin.site.site_title = "AI Deployment Admin"
admin.site.index_title = "จัดการเว็บไซต์"

urlpatterns = [
    path("", blog_views.index, name="index"),
    path("blog/", include("blog.urls")),
    path("summernote/", include("django_summernote.urls")),
    path("admin/", admin.site.urls),
]

# ตอนพัฒนาในเครื่อง ให้ Django เสิร์ฟรูปที่อัปโหลดเอง (บนเซิร์ฟเวอร์ Apache เสิร์ฟให้)
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
