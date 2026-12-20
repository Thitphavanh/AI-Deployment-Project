from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render

from .models import Category, Post


def index(request):
    posts = Post.objects.published().select_related("category", "author")
    featured = posts.filter(is_featured=True).first() or posts.first()
    latest = posts.exclude(pk=featured.pk)[:6] if featured else []
    categories = (
        Category.objects.annotate(
            n=Count("posts", filter=Q(posts__status=Post.Status.PUBLISHED))
        ).filter(n__gt=0)
    )
    return render(request, "index.html", {
        "featured": featured,
        "latest": latest,
        "categories": categories,
        "post_total": posts.count(),
    })


def post_list(request):
    posts = Post.objects.published().select_related("category", "author")
    q = request.GET.get("q", "").strip()
    category = None
    if slug := request.GET.get("category"):
        category = get_object_or_404(Category, slug=slug)
        posts = posts.filter(category=category)
    if q:
        posts = posts.filter(Q(title__icontains=q) | Q(excerpt__icontains=q) | Q(content__icontains=q))
    page = Paginator(posts, 9).get_page(request.GET.get("page"))
    return render(request, "blog/post_list.html", {
        "page_obj": page,
        "q": q,
        "category": category,
        "categories": Category.objects.all(),
    })


def post_detail(request, slug):
    post = get_object_or_404(Post.objects.select_related("category", "author"), slug=slug)
    # ฉบับร่างดูได้เฉพาะทีมงาน (ใช้พรีวิวก่อนเผยแพร่)
    is_live = Post.objects.published().filter(pk=post.pk).exists()
    if not is_live and not request.user.is_staff:
        raise Http404
    related = (
        Post.objects.published().filter(category=post.category).exclude(pk=post.pk)[:3]
        if post.category else []
    )
    return render(request, "blog/post_detail.html", {
        "post": post,
        "related": related,
        "is_preview": not is_live,
    })
