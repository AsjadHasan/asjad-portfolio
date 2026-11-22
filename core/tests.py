"""Public content, visibility, admin access, form and regression tests."""
from datetime import date

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import (
    Achievement, BlogPost, CodingSolution, ContactMessage, NavigationLink,
    Page, PageBlock, Project, SiteSettings, TravelEntry,
)


class PortfolioTests(TestCase):
    """Regression tests carried forward from the original starter."""
    def setUp(self):
        self.project = Project.objects.create(
            title="Sample Toolkit", slug="sample-toolkit", category="support",
            summary="Sample summary", description="Sample description",
            technologies="Python, Windows",
        )

    def test_homepage_loads_with_project(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sample Toolkit")

    def test_project_detail_page(self):
        response = self.client.get(self.project.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sample description")

    def test_hidden_project_not_public(self):
        self.project.is_published = False
        self.project.save()
        self.assertEqual(self.client.get(self.project.get_absolute_url()).status_code, 404)

    def test_contact_form_saves(self):
        response = self.client.post(reverse("core:home"), {
            "name": "Visitor", "email": "visitor@example.com", "message": "Hello!", "website": "",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_honeypot_rejects_spam(self):
        response = self.client.post(reverse("core:home"), {
            "name": "Bot", "email": "bot@example.com", "message": "Spam", "website": "https://spam.example",
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)


class CMSPageTests(TestCase):
    """Custom pages and their navigation are exclusively controlled in admin."""
    def setUp(self):
        self.page = Page.objects.create(title="Photography", slug="photography", summary="My photos")
        self.block = PageBlock.objects.create(page=self.page, block_type="heading", title="Street Scenes", order=1)

    def test_draft_page_is_private(self):
        self.assertEqual(self.client.get(self.page.get_absolute_url()).status_code, 404)
        response = self.client.get(reverse("core:home"))
        self.assertNotContains(response, "Photography")

    def test_published_page_and_heading_appear(self):
        self.page.is_published = True
        self.page.save()
        response = self.client.get(self.page.get_absolute_url())
        self.assertContains(response, "Street Scenes")
        self.assertContains(self.client.get(reverse("core:home")), "Photography")

    def test_page_hide_from_navigation_only(self):
        self.page.is_published = True
        self.page.show_in_navigation = False
        self.page.save()
        self.assertEqual(self.client.get(self.page.get_absolute_url()).status_code, 200)
        self.assertNotContains(self.client.get(reverse("core:home")), "Photography")

    def test_hidden_block_not_displayed(self):
        self.page.is_published = True
        self.page.save()
        self.block.is_visible = False
        self.block.save()
        self.assertNotContains(self.client.get(self.page.get_absolute_url()), "Street Scenes")

    def test_code_escaped_in_editor_block(self):
        self.page.is_published = True
        self.page.save()
        PageBlock.objects.create(page=self.page, block_type="code", content="<script>alert(1)</script>", order=3)
        response = self.client.get(self.page.get_absolute_url())
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")
        self.assertNotContains(response, "<script>alert(1)</script>")

    def test_external_navigation_link(self):
        NavigationLink.objects.create(label="My GitHub", url="https://github.com/", is_visible=True)
        self.assertContains(self.client.get(reverse("core:home")), "My GitHub")


class CollectionsTests(TestCase):
    """Published/draft rules for each blog-style module."""
    def setUp(self):
        self.blog = BlogPost.objects.create(title="Debugging Windows", slug="debugging-windows", excerpt="Fix it", body="Details")
        self.code = CodingSolution.objects.create(title="OOP Sample", slug="oop-sample", problem="Print hi", solution_code="print('hi')")
        self.travel = TravelEntry.objects.create(title="Kyoto Walk", slug="kyoto-walk", excerpt="Memories", story="A nice day")
        self.achievement = Achievement.objects.create(title="Excellent Student Award", kind="award", issuer="University")

    def test_drafts_hidden_from_all_lists(self):
        for name, word in [("core:blog_list", "Debugging Windows"), ("core:coding_list", "OOP Sample"), ("core:travel_list", "Kyoto Walk"), ("core:achievement_list", "Excellent Student Award")]:
            self.assertNotContains(self.client.get(reverse(name)), word)

    def test_draft_details_not_public(self):
        for entry in [self.blog, self.code, self.travel]:
            self.assertEqual(self.client.get(entry.get_absolute_url()).status_code, 404)

    def test_publishing_blog(self):
        self.blog.is_published = True
        self.blog.save()
        self.assertContains(self.client.get(reverse("core:blog_list")), "Debugging Windows")
        self.assertContains(self.client.get(self.blog.get_absolute_url()), "Details")

    def test_publishing_code_and_escaping_code(self):
        self.code.is_published = True
        self.code.solution_code = "<script>alert(1)</script>"
        self.code.save()
        response = self.client.get(self.code.get_absolute_url())
        self.assertContains(response, "&lt;script&gt;alert(1)&lt;/script&gt;")

    def test_publishing_travel_and_achievement(self):
        self.travel.is_published = True
        self.achievement.is_published = True
        self.travel.save()
        self.achievement.save()
        self.assertContains(self.client.get(reverse("core:travel_list")), "Kyoto Walk")
        self.assertContains(self.client.get(reverse("core:achievement_list")), "Excellent Student Award")

    def test_blog_search(self):
        self.blog.is_published = True
        self.blog.save()
        self.assertContains(self.client.get(reverse("core:blog_list") + "?q=Windows"), "Debugging Windows")
        self.assertNotContains(self.client.get(reverse("core:blog_list") + "?q=unrelated"), "Debugging Windows")


class AdminSecurityTests(TestCase):
    """Unauthenticated visitors cannot enter the management dashboard."""
    def test_admin_requires_login(self):
        response = self.client.get(reverse("admin:index"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("login", response["Location"])

    def test_staff_login_reaches_dashboard(self):
        user = get_user_model().objects.create_superuser("owner", "owner@example.com", "safe-example-password")
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse("admin:index")).status_code, 200)
