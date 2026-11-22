"""Public-facing pages, always excluding unpublished content."""
from django.contrib import messages
from django.db.models import Q
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods

from .forms import ContactForm
from .models import Achievement, BlogPost, CodingSolution, Experience, Page, Project, SkillGroup, TravelEntry, HomeSection, Education, ContentText


def content_copy(key, fallback):
    value = ContentText.objects.filter(key=key).values_list("text", flat=True).first()
    return fallback if value is None else value


def home(request):
    """Homepage with career-first content, highlights, and validated contact form."""
    contact_form = ContactForm(request.POST or None)
    contact_form.fields["name"].widget.attrs["placeholder"] = content_copy("contact_name_placeholder", "Your name")
    contact_form.fields["email"].widget.attrs["placeholder"] = content_copy("contact_email_placeholder", "you@example.com")
    contact_form.fields["message"].widget.attrs["placeholder"] = content_copy("contact_message_placeholder", "Tell me about your opportunity or project...")
    if request.method == "POST" and contact_form.is_valid():
        contact_form.save()
        messages.success(request, content_copy("contact_success", "Thanks for reaching out! Your message has been saved."))
        return redirect(reverse("core:home") + "#contact")

    sections = HomeSection.objects.filter(is_visible=True)
    if not (request.user.is_staff and request.GET.get("preview") == "1"):
        sections = sections.filter(is_published=True)
    sections = list(sections.prefetch_related("items"))
    if not sections and not HomeSection.objects.exists():
        # First-run fallback; the seed command populates actual editable records.
        sections = [HomeSection(key=k, label=k.title(), heading=k.title()) for k in
                    ("hero", "about", "projects", "skills", "journey", "education", "articles", "cv", "contact")]
    for sec in sections:
        sec.visible_items = [item for item in sec.items.all() if item.is_visible] if sec.pk else []
    return render(request, "core/home.html", {
        "home_sections": sections,
        "education_list": Education.objects.filter(is_visible=True),
        "projects": Project.objects.filter(is_published=True),
        "experiences": Experience.objects.filter(is_visible=True),
        "skill_groups": SkillGroup.objects.filter(is_visible=True),
        "latest_posts": BlogPost.objects.published()[:3],
        "latest_solutions": CodingSolution.objects.published()[:3],
        "latest_travel": TravelEntry.objects.published()[:2],
        "featured_achievements": Achievement.objects.published().filter(featured=True)[:3],
        "contact_form": contact_form,
        "form_has_errors": request.method == "POST" and not contact_form.is_valid(),
    })


def project_detail(request, slug):
    """Only published projects are accessible."""
    return render(request, "core/project_detail.html", {
        "project": get_object_or_404(Project, slug=slug, is_published=True),
    })


def page_detail(request, slug):
    """Render any admin-created Page and its ordered reusable blocks."""
    page = get_object_or_404(Page.objects.published(), slug=slug)
    return render(request, "core/page_detail.html", {"page": page, "blocks": page.blocks.filter(is_visible=True)})


def blog_list(request):
    """List published blog posts; support plain-text search."""
    query = request.GET.get("q", "").strip()[:100]
    posts = BlogPost.objects.published()
    if query:
        posts = posts.filter(Q(title__icontains=query) | Q(excerpt__icontains=query) | Q(tags__icontains=query))
    return render(request, "core/content_list.html", {"heading": content_copy("blog_list_heading", "Blog & Learning"), "intro": content_copy("blog_list_intro", "Technical articles, tutorials and a running learning journal."), "items": Paginator(posts, 12).get_page(request.GET.get("page")), "kind": "blog", "search": query})


def blog_detail(request, slug):
    return render(request, "core/article_detail.html", {"item": get_object_or_404(BlogPost.objects.published(), slug=slug), "kind": "blog", "back_url_name": "core:blog_list"})


def coding_list(request):
    query = request.GET.get("q", "").strip()[:100]
    solutions = CodingSolution.objects.published()
    if query:
        solutions = solutions.filter(Q(title__icontains=query) | Q(topics__icontains=query) | Q(language__icontains=query))
    return render(request, "core/content_list.html", {"heading": content_copy("coding_list_heading", "Coding Lab"), "intro": content_copy("coding_list_intro", "Programming problems, working solutions and lessons learned."), "items": Paginator(solutions, 12).get_page(request.GET.get("page")), "kind": "coding", "search": query})


def coding_detail(request, slug):
    return render(request, "core/article_detail.html", {"item": get_object_or_404(CodingSolution.objects.published(), slug=slug), "kind": "coding", "back_url_name": "core:coding_list"})


def travel_list(request):
    return render(request, "core/content_list.html", {"heading": content_copy("travel_list_heading", "Life & Travel Journal"), "intro": content_copy("travel_list_intro", "Travel stories and meaningful moments away from the keyboard."), "items": Paginator(TravelEntry.objects.published(), 12).get_page(request.GET.get("page")), "kind": "travel"})


def travel_detail(request, slug):
    return render(request, "core/article_detail.html", {"item": get_object_or_404(TravelEntry.objects.published(), slug=slug), "kind": "travel", "back_url_name": "core:travel_list"})


def achievement_list(request):
    return render(request, "core/achievements.html", {"achievements": Achievement.objects.published()})
