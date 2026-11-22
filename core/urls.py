"""Namespaced public URLs, keeping the original homepage and projects intact."""
from django.urls import path
from . import views, services

app_name = "core"
urlpatterns = [
    path("studio/", services.studio, name="studio"),
    path("cv/", services.cv_preview, name="cv"),
    path("cv/<str:style>/", services.cv_preview, name="cv_style"),
    path("cv/<str:style>/download/", services.cv_pdf, name="cv_pdf"),
    path("", views.home, name="home"),
    path("projects/<slug:slug>/", views.project_detail, name="project_detail"),
    path("pages/<slug:slug>/", views.page_detail, name="page_detail"),
    path("blog/", views.blog_list, name="blog_list"),
    path("blog/<slug:slug>/", views.blog_detail, name="blog_detail"),
    path("coding-lab/", views.coding_list, name="coding_list"),
    path("coding-lab/<slug:slug>/", views.coding_detail, name="coding_detail"),
    path("journal/", views.travel_list, name="travel_list"),
    path("journal/<slug:slug>/", views.travel_detail, name="travel_detail"),
    path("achievements/", views.achievement_list, name="achievement_list"),
]
