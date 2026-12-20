from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Post


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_superuser("admin", "a@example.com", "pass12345!")
        call_command("seed_ai_posts", count=5, author="admin", verbosity=0)

    def test_seed_creates_posts(self):
        self.assertEqual(Post.objects.published().count(), 5)

    def test_seed_is_idempotent(self):
        call_command("seed_ai_posts", count=5, author="admin", verbosity=0)
        self.assertEqual(Post.objects.count(), 5)

    def test_pages(self):
        post = Post.objects.first()
        for url in ["/", reverse("blog:post_list"), post.get_absolute_url(),
                    reverse("blog:post_list") + "?q=SSH",
                    reverse("blog:post_list") + "?category=security"]:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_admin_redirects_to_login(self):
        self.assertEqual(self.client.get("/admin/").status_code, 302)

    def test_draft_hidden_from_public(self):
        draft = Post.objects.create(title="Draft post", content="<p>x</p>", author=self.user)
        self.assertEqual(self.client.get(draft.get_absolute_url()).status_code, 404)
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(draft.get_absolute_url()).status_code, 200)

    def test_thai_title_gets_slug(self):
        post = Post.objects.create(title="ทดสอบภาษาไทย", content="<p>x</p>", author=self.user)
        self.assertTrue(post.slug.startswith("post-"))
