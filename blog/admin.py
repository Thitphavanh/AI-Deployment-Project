from django.contrib import admin
from django_summernote.admin import SummernoteModelAdmin

from .models import Category, Post


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "post_count")
    search_fields = ("name",)

    @admin.display(description="จำนวนบทความ")
    def post_count(self, obj):
        return obj.posts.count()


@admin.register(Post)
class PostAdmin(SummernoteModelAdmin):
    summernote_fields = ("content",)
    list_display = ("title", "category", "author", "status", "is_featured", "published_at")
    list_filter = ("status", "is_featured", "category", "series", "published_at")
    list_editable = ("status", "is_featured")
    search_fields = ("title", "excerpt", "content")
    date_hierarchy = "published_at"
    autocomplete_fields = ("category",)
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        (None, {"fields": ("title", "slug", "category", "excerpt", "content", "thumbnail")}),
        ("การเผยแพร่", {"fields": ("status", "is_featured", "published_at", "author")}),
        ("ชุดบทความ", {"fields": ("series", "series_order")}),
        ("ข้อมูลระบบ", {"fields": ("created_at", "updated_at"), "classes": ("collapse",)}),
    )

    def get_changeform_initial_data(self, request):
        initial = super().get_changeform_initial_data(request)
        initial.setdefault("author", request.user.pk)
        return initial
