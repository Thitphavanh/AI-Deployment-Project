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

    def test_load_guides(self):
        from blog.management.commands.load_guides import CONTENT_DIR
        n_files = len(list(CONTENT_DIR.glob("*.md")))
        before = Post.objects.count()
        call_command("load_guides", author="admin", verbosity=0)
        self.assertEqual(Post.objects.count(), before + n_files)
        # รันซ้ำไม่สร้างซ้ำ
        call_command("load_guides", author="admin", verbosity=0)
        self.assertEqual(Post.objects.count(), before + n_files)

        overview = Post.objects.get(slug="deploy-django-apache-guide")
        part1 = Post.objects.get(slug="deploy-1-ssh-key")
        self.assertIn("<table>", overview.content)
        self.assertIn("<pre><code", part1.content)
        r = self.client.get(part1.get_absolute_url())
        self.assertContains(r, "ชุดบทความ")
        self.assertContains(r, overview.get_absolute_url())   # ตอนก่อนหน้า
        self.assertContains(r, "deploy-2-server-setup")       # ตอนถัดไป

        # --update เขียนทับเนื้อหาที่แก้ไว้
        Post.objects.filter(pk=part1.pk).update(content="<p>edited</p>")
        call_command("load_guides", author="admin", update=True, verbosity=0)
        part1.refresh_from_db()
        self.assertIn("ssh-keygen", part1.content)

    def test_thai_title_gets_slug(self):
        post = Post.objects.create(title="ทดสอบภาษาไทย", content="<p>x</p>", author=self.user)
        self.assertTrue(post.slug.startswith("post-"))
