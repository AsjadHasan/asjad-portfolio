"""Single-owner content management interface built on the Django Admin."""
from django.contrib import admin
from .models import (
    Achievement, BlogPost, CodingSolution, ContactMessage, Experience,
    NavigationLink, Page, PageBlock, Project, SiteSettings, SkillGroup, MediaAsset, TravelEntry, TravelPhoto,
)

admin.site.site_header = "ASJAD / DEV — Content Studio"
admin.site.site_title = "Portfolio CMS"
admin.site.index_title = "Manage your digital home"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    """Keep a single settings record, while allowing regular editing."""
    fieldsets = (
        ("Identity & hero", {"fields": ("display_name", "hero_eyebrow", "hero_headline", "hero_highlight", "hero_intro", "about_intro", "about_background", "about_focus")}),
        ("Links & uploads", {"fields": ("contact_email", "github_url", "linkedin_url", "cv")}),
    )

    def has_add_permission(self, request):
        return super().has_add_permission(request) and not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SkillGroup)
class SkillGroupAdmin(admin.ModelAdmin):
    list_display = ("title", "sort_order", "is_visible")
    list_editable = ("sort_order", "is_visible")


@admin.register(MediaAsset)
class MediaAssetAdmin(admin.ModelAdmin):
    list_display = ("title", "alt_text", "uploaded_at")
    search_fields = ("title", "alt_text", "caption")


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "featured", "is_published", "sort_order", "updated_at")
    list_filter = ("category", "featured", "is_published")
    list_editable = ("featured", "is_published", "sort_order")
    search_fields = ("title", "description", "technologies")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        ("Project", {"fields": ("title", "slug", "category", "summary", "description", "cover_image")}),
        ("Technical details", {"fields": ("technologies", "key_features", "github_url", "demo_url")}),
        ("Publish", {"fields": ("featured", "is_published", "sort_order")}),
    )


class PageBlockInline(admin.StackedInline):
    model = PageBlock
    extra = 1
    fields = ("order", "block_type", "title", "content", "image", "media_asset", "image_alt", "link_text", "link_url", "language", "is_visible")
    show_change_link = True


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = ("title", "slug", "layout", "is_published", "show_in_navigation", "menu_order")
    list_editable = ("is_published", "show_in_navigation", "menu_order")
    list_filter = ("is_published", "layout", "show_in_navigation")
    search_fields = ("title", "summary")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [PageBlockInline]
    fieldsets = (
        ("Page information", {"fields": ("title", "slug", "summary", "layout", "cover_image", "meta_description")}),
        ("Visibility & navigation", {"fields": ("is_published", "show_in_navigation", "menu_order")}),
    )


@admin.register(NavigationLink)
class NavigationLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "url", "sort_order", "is_visible")
    list_editable = ("sort_order", "is_visible")


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "is_published", "featured", "published_on", "updated_at")
    list_filter = ("category", "is_published", "featured")
    list_editable = ("is_published", "featured")
    search_fields = ("title", "excerpt", "tags", "body")
    prepopulated_fields = {"slug": ("title",)}
    date_hierarchy = "created_at"


@admin.register(CodingSolution)
class CodingSolutionAdmin(admin.ModelAdmin):
    list_display = ("title", "language", "difficulty", "is_published", "solved_on")
    list_editable = ("is_published",)
    list_filter = ("language", "is_published")
    search_fields = ("title", "problem", "topics")
    prepopulated_fields = {"slug": ("title",)}


class TravelPhotoInline(admin.TabularInline):
    model = TravelPhoto
    extra = 1
    fields = ("image", "caption", "order")


@admin.register(TravelEntry)
class TravelEntryAdmin(admin.ModelAdmin):
    list_display = ("title", "location", "visited_on", "is_published", "updated_at")
    list_editable = ("is_published",)
    list_filter = ("is_published",)
    search_fields = ("title", "location", "story")
    prepopulated_fields = {"slug": ("title",)}
    inlines = [TravelPhotoInline]


@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ("title", "kind", "issuer", "earned_on", "is_published", "featured")
    list_filter = ("kind", "is_published", "featured")
    list_editable = ("is_published", "featured")
    search_fields = ("title", "issuer")


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("job_title", "organization", "employment_type", "sort_order", "is_visible")
    list_editable = ("sort_order", "is_visible")
    search_fields = ("job_title", "organization")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "created_at", "is_read")
    list_editable = ("is_read",)
    search_fields = ("name", "email", "message")
    readonly_fields = ("name", "email", "message", "created_at")

    def has_add_permission(self, request):
        return False


# Full site CRUD & visual design management.
from .models import ContentText, HomeSection, SectionItem, Education, DesignSettings, DesignRevision, CVSettings

admin.site.site_header = 'ASJAD / DEV — Content Studio'
admin.site.site_title = 'ASJAD / DEV CMS'
admin.site.index_title = 'Edit all content here; open /studio/ for the premium visual dashboard.'

@admin.register(ContentText)
class ContentTextAdmin(admin.ModelAdmin):
    list_display = ('key','group','preview','updated_at')
    list_filter = ('group',)
    search_fields = ('key','text','group')
    list_per_page = 50
    @admin.display(description='Display text')
    def preview(self,obj):return obj.text[:75]

class SectionItemInline(admin.StackedInline):
    model = SectionItem
    extra = 0
    fields = ('sort_order','item_type','title','subtitle','body','icon','image','alt_text','link_label','link_url','is_visible')

@admin.register(HomeSection)
class HomeSectionAdmin(admin.ModelAdmin):
    list_display=('label','key','layout','columns','sort_order','is_visible','is_published')
    list_editable=('layout','columns','sort_order','is_visible','is_published')
    list_filter=('layout','is_visible','is_published')
    search_fields=('key','label','heading','description')
    prepopulated_fields={'key':('label',)}
    inlines=[SectionItemInline]

@admin.register(SectionItem)
class SectionItemAdmin(admin.ModelAdmin):
    list_display=('title','section','item_type','sort_order','is_visible')
    list_editable=('sort_order','is_visible')
    list_filter=('section','item_type','is_visible')

@admin.register(Education)
class EducationAdmin(admin.ModelAdmin):
    list_display=('degree','institution','period','sort_order','is_visible','include_in_cv')
    list_editable=('sort_order','is_visible','include_in_cv')

@admin.register(DesignSettings)
class DesignSettingsAdmin(admin.ModelAdmin):
    list_display=('name','primary_color','background_color','font_family','button_style')
    def has_add_permission(self,request):return False
    def has_delete_permission(self,request,obj=None):return False
    def has_change_permission(self,request,obj=None):
        return super().has_change_permission(request,obj) and (obj is None or obj.name=='draft')

@admin.register(DesignRevision)
class DesignRevisionAdmin(admin.ModelAdmin):
    list_display=('created_at','published_by')
    readonly_fields=('snapshot','created_at','published_by')
    def has_add_permission(self,request):return False
    def has_change_permission(self,request,obj=None):return False
    def has_delete_permission(self,request,obj=None):return False

@admin.register(CVSettings)
class CVSettingsAdmin(admin.ModelAdmin):
    def has_add_permission(self,request):return super().has_add_permission(request) and not CVSettings.objects.exists()
    def has_delete_permission(self,request,obj=None):return False

# Customize the existing content collections to support CV selection, profile photos and menus.
SiteSettingsAdmin.fieldsets = (
    ('Public identity and images', {'fields':('display_name','profile_photo','cv_photo','role_line','availability_line','location_line')}),
    ('Biography and contact', {'fields':('about_intro','about_background','about_focus','contact_email','github_url','linkedin_url','footer_note')}),
    ('Legacy hero fields and optional CV upload', {'fields':('hero_eyebrow','hero_headline','hero_highlight','hero_intro','cv')}),
)
ProjectAdmin.list_display=('title','category','is_published','featured','include_in_cv','sort_order','updated_at')
ProjectAdmin.list_editable=('is_published','featured','include_in_cv','sort_order')
SkillGroupAdmin.list_display=('title','is_visible','include_in_cv','sort_order')
SkillGroupAdmin.list_editable=('is_visible','include_in_cv','sort_order')
ExperienceAdmin.list_display=('job_title','organization','is_visible','include_in_cv','sort_order')
ExperienceAdmin.list_editable=('is_visible','include_in_cv','sort_order')
NavigationLinkAdmin.list_display=('label','url','placement','is_cta','is_visible','sort_order')
NavigationLinkAdmin.list_editable=('placement','is_cta','is_visible','sort_order')
