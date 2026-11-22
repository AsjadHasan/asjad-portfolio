"""Models for a long-lived personal CMS and IT-focused portfolio."""
from django.core.validators import FileExtensionValidator, RegexValidator
from django.core.exceptions import ValidationError
from django.db import models
from django.urls import reverse


class PublishedQuerySet(models.QuerySet):
    """Common shortcut for content visitors are allowed to see."""
    def published(self):
        return self.filter(is_published=True)


class Publishable(models.Model):
    """Shared draft/publish flag for public content."""
    is_published = models.BooleanField(default=False, help_text="Uncheck to save as draft and hide from visitors.")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = PublishedQuerySet.as_manager()

    class Meta:
        abstract = True


class SiteSettings(models.Model):
    """Editable homepage information; only the first row is used."""
    display_name = models.CharField(max_length=100, default="Asjad Hasan")
    hero_eyebrow = models.CharField(max_length=130, default="HELLO, WORLD! I'M ASJAD HASAN")
    hero_headline = models.CharField(max_length=120, default="I make tech work.")
    hero_highlight = models.CharField(max_length=120, default="And make it human.")
    hero_intro = models.TextField(default="I'm an IT-focused professional based in Japan, combining Python automation, technical support, and ERP knowledge to solve real-world problems.")
    about_intro = models.TextField(blank=True, default="My background brings together IT education, hands-on operations, and an interest in helping people through technology.")
    about_background = models.TextField(default="I earned an MSc in Information Technology, specializing in ERP, from the Kyoto College of Graduate Studies for Informatics. Alongside Python and SAP, I've gained real-world experience coordinating teams, checking quality, and solving operational problems.")
    about_focus = models.TextField(default="Today I'm developing practical projects that turn this mix of technical and people skills into a career in IT support and software solutions.")
    contact_email = models.EmailField(blank=True)
    github_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    cv = models.FileField(upload_to="cv/", blank=True, validators=[FileExtensionValidator(["pdf"])], help_text="Upload a reviewed PDF CV. Keep private information out of public copies.")
    profile_photo = models.ImageField(upload_to="profile/", blank=True)
    cv_photo = models.ImageField(upload_to="profile/cv/", blank=True)
    role_line = models.CharField(max_length=220, default="IT Support • Python • ERP / SAP")
    availability_line = models.CharField(max_length=120, default="IT SUPPORT • PYTHON • ERP • PROBLEM SOLVING")
    location_line = models.CharField(max_length=100, default="Based in Japan")
    footer_note = models.CharField(max_length=240, default="Built with care, curiosity and Django.")
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Site settings"

    def __str__(self):
        return "Portfolio settings"


class SkillGroup(models.Model):
    """Editable technical skill cards on the homepage."""
    title = models.CharField(max_length=120)
    description = models.TextField()
    skills = models.CharField(max_length=260, help_text="Comma-separated skill names")
    symbol = models.CharField(max_length=10, default="⌘")
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    include_in_cv = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "pk"]

    @property
    def skill_list(self):
        return [s.strip() for s in self.skills.split(",") if s.strip()]

    def __str__(self):
        return self.title


class MediaAsset(models.Model):
    """Reusable image library for dynamic pages."""
    title = models.CharField(max_length=120)
    image = models.ImageField(upload_to="library/%Y/%m/")
    alt_text = models.CharField(max_length=180)
    caption = models.CharField(max_length=220, blank=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return self.title


class Project(models.Model):
    """Existing project model retained to preserve original database migrations and data."""
    class Category(models.TextChoices):
        SUPPORT = "support", "IT Support"
        PYTHON = "python", "Python & Automation"
        ERP = "erp", "ERP & SAP"
        WEB = "web", "Web Development"

    title = models.CharField(max_length=120)
    slug = models.SlugField(unique=True, help_text="Used in the project page URL")
    category = models.CharField(max_length=20, choices=Category.choices)
    summary = models.CharField(max_length=270)
    description = models.TextField(help_text="Explain the real features and practical value")
    technologies = models.CharField(max_length=250, help_text="Comma-separated, e.g. Python, Windows, CLI")
    key_features = models.TextField(blank=True, help_text="One feature per line")
    github_url = models.URLField(blank=True)
    demo_url = models.URLField(blank=True)
    featured = models.BooleanField(default=True)
    is_published = models.BooleanField(default=True)
    sort_order = models.PositiveSmallIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)
    cover_image = models.ImageField(upload_to="projects/%Y/%m/", blank=True)
    include_in_cv = models.BooleanField(default=False)

    class Meta:
        ordering = ["sort_order", "-updated_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:project_detail", kwargs={"slug": self.slug})

    @property
    def technology_list(self):
        return [t.strip() for t in self.technologies.split(",") if t.strip()]

    @property
    def feature_list(self):
        return [x.strip() for x in self.key_features.splitlines() if x.strip()]


class Page(Publishable):
    """A brand-new site page created without changing Python or HTML."""
    class Layout(models.TextChoices):
        STANDARD = "standard", "Standard blocks"
        GALLERY = "gallery", "Gallery-style blocks"
        TIMELINE = "timeline", "Timeline-style blocks"

    title = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, help_text="Example: photography gives /pages/photography/")
    summary = models.CharField(max_length=300, blank=True)
    layout = models.CharField(max_length=20, choices=Layout.choices, default=Layout.STANDARD)
    cover_image = models.ImageField(upload_to="pages/%Y/%m/", blank=True)
    show_in_navigation = models.BooleanField(default=True)
    menu_order = models.PositiveSmallIntegerField(default=50)
    meta_description = models.CharField(max_length=160, blank=True)

    class Meta:
        ordering = ["menu_order", "title"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:page_detail", kwargs={"slug": self.slug})


class PageBlock(models.Model):
    """Reorderable blocks: a heading may start a new section on any page."""
    class Type(models.TextChoices):
        HEADING = "heading", "Heading / section title"
        TEXT = "text", "Text paragraph"
        IMAGE = "image", "Image / gallery item"
        QUOTE = "quote", "Quote"
        CODE = "code", "Code snippet"
        LINK = "link", "Link / call to action"
        DIVIDER = "divider", "Divider"

    page = models.ForeignKey(Page, on_delete=models.CASCADE, related_name="blocks")
    block_type = models.CharField(max_length=12, choices=Type.choices, default=Type.TEXT)
    title = models.CharField(max_length=150, blank=True)
    content = models.TextField(blank=True, help_text="Plain text: line breaks are preserved; code is displayed literally.")
    image = models.ImageField(upload_to="page_blocks/%Y/%m/", blank=True)
    media_asset = models.ForeignKey(MediaAsset, on_delete=models.SET_NULL, blank=True, null=True, help_text="Or choose an image already in Media Library")
    image_alt = models.CharField(max_length=180, blank=True, help_text="Describe the image for screen readers")
    link_text = models.CharField(max_length=80, blank=True)
    link_url = models.URLField(blank=True)
    language = models.CharField(max_length=30, blank=True, default="python", help_text="For code labels (e.g. python or sql)")
    order = models.PositiveIntegerField(default=0)
    is_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return f"{self.page.title}: {self.get_block_type_display()} #{self.order}"


class NavigationLink(models.Model):
    """Additional external menu links, beyond automatically included Pages."""
    label = models.CharField(max_length=50)
    url = models.CharField(max_length=400, help_text="Full https:// URL or an internal /path/#anchor")
    placement = models.CharField(max_length=12, choices=[("header", "Header"), ("footer", "Footer"), ("both", "Both")], default="header")
    is_cta = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=90)
    is_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "label"]

    def clean(self):
        super().clean()
        if self.url and not self.url.startswith(("/", "#", "https://", "http://")):
            raise ValidationError({"url": "Use a safe /path, #anchor, or https:// URL."})

    @property
    def is_external(self):
        return self.url.startswith(("https://", "http://"))

    def __str__(self):
        return self.label


class BlogPost(Publishable):
    """Technical notes, tutorials, learning journals and personal essays."""
    class Category(models.TextChoices):
        TECH = "tech", "Technology"
        LEARNING = "learning", "Learning Journal"
        PERSONAL = "personal", "Personal"

    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    category = models.CharField(max_length=20, choices=Category.choices, default=Category.TECH)
    excerpt = models.CharField(max_length=300)
    body = models.TextField(help_text="Write plain text. Paragraph breaks are preserved safely.")
    cover_image = models.ImageField(upload_to="blog/%Y/%m/", blank=True)
    tags = models.CharField(max_length=200, blank=True, help_text="Comma-separated")
    featured = models.BooleanField(default=False)
    published_on = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ["-published_on", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:blog_detail", kwargs={"slug": self.slug})


class CodingSolution(Publishable):
    """Archive of solved programming exercises, with safely escaped source code."""
    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    difficulty = models.CharField(max_length=30, default="Practice")
    language = models.CharField(max_length=40, default="Python")
    problem = models.TextField()
    solution_code = models.TextField()
    explanation = models.TextField(blank=True)
    topics = models.CharField(max_length=220, blank=True)
    github_url = models.URLField(blank=True)
    solved_on = models.DateField(blank=True, null=True)

    class Meta:
        ordering = ["-solved_on", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:coding_detail", kwargs={"slug": self.slug})


class TravelEntry(Publishable):
    """Private drafts or published travel and life memories."""
    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    location = models.CharField(max_length=160, blank=True)
    visited_on = models.DateField(blank=True, null=True)
    excerpt = models.CharField(max_length=300)
    story = models.TextField()
    cover_image = models.ImageField(upload_to="travel/%Y/%m/", blank=True)

    class Meta:
        ordering = ["-visited_on", "-created_at"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("core:travel_detail", kwargs={"slug": self.slug})


class TravelPhoto(models.Model):
    """Photos attached to a travel story, editable inline in Django Admin."""
    entry = models.ForeignKey(TravelEntry, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="travel/gallery/%Y/%m/")
    caption = models.CharField(max_length=180, blank=True)
    order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]

    def __str__(self):
        return self.caption or f"Photo #{self.pk or 'new'}"


class Achievement(Publishable):
    """Awards and certificates with optional images, documents and verification."""
    class Kind(models.TextChoices):
        AWARD = "award", "Award"
        CERTIFICATE = "certificate", "Certificate"

    title = models.CharField(max_length=180)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.CERTIFICATE)
    issuer = models.CharField(max_length=160)
    earned_on = models.DateField(blank=True, null=True)
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to="achievements/%Y/%m/", blank=True)
    document = models.FileField(upload_to="achievements/documents/%Y/%m/", blank=True, validators=[FileExtensionValidator(["pdf"])])
    verification_url = models.URLField(blank=True)
    featured = models.BooleanField(default=False)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "-earned_on", "-created_at"]

    def __str__(self):
        return self.title


class Experience(models.Model):
    """Editable work and teaching experience for the homepage."""
    job_title = models.CharField(max_length=140)
    organization = models.CharField(max_length=160)
    employment_type = models.CharField(max_length=50, blank=True, help_text="Full-time, Part-time, Teaching Assistant, etc.")
    date_range = models.CharField(max_length=90, help_text="E.g. Oct 2024 – Sep 2025")
    description = models.TextField()
    sort_order = models.PositiveSmallIntegerField(default=0)
    is_visible = models.BooleanField(default=True)
    include_in_cv = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "pk"]

    def __str__(self):
        return f"{self.job_title} — {self.organization}"


class ContactMessage(models.Model):
    """Visitor correspondence visible only to authenticated staff."""
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField(max_length=3000)
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} — {self.created_at:%Y-%m-%d}"


class ContentText(models.Model):
    """Every small display label or button can be modified without source editing."""
    key = models.SlugField(unique=True, max_length=120)
    group = models.CharField(max_length=60, default="General")
    text = models.TextField(blank=True)
    notes = models.CharField(max_length=240, blank=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["group", "key"]
    def __str__(self):
        return f"{self.group}: {self.key}"


class HomeSection(models.Model):
    """Full admin control of the homepage's ordered, responsive section components."""
    LAYOUTS = [("auto", "Responsive default"), ("grid", "Card grid"), ("split", "Two columns"), ("stack", "Single column"), ("timeline", "Timeline")]
    key = models.SlugField(unique=True)
    label = models.CharField(max_length=100)
    eyebrow = models.CharField(max_length=160, blank=True)
    heading = models.CharField(max_length=230, blank=True)
    highlight = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    layout = models.CharField(max_length=12, choices=LAYOUTS, default="auto")
    columns = models.PositiveSmallIntegerField(default=3)
    sort_order = models.PositiveIntegerField(default=10)
    is_visible = models.BooleanField(default=True)
    is_published = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        ordering = ["sort_order", "pk"]
    def clean(self):
        if self.columns not in (1, 2, 3, 4):
            raise ValidationError({"columns": "Set 1–4 columns; mobile stacks automatically."})
    def __str__(self):
        return self.label


class SectionItem(models.Model):
    """Reusable no-code card, text, button, image, quote or statistic."""
    TYPES = [("card", "Card"), ("text", "Text"), ("button", "Button"), ("image", "Image"), ("quote", "Quote"), ("stat", "Statistic")]
    section = models.ForeignKey(HomeSection, on_delete=models.CASCADE, related_name="items")
    item_type = models.CharField(max_length=10, choices=TYPES, default="card")
    title = models.CharField(max_length=180, blank=True)
    subtitle = models.CharField(max_length=180, blank=True)
    body = models.TextField(blank=True)
    icon = models.CharField(max_length=30, blank=True)
    image = models.ImageField(upload_to="sections/", blank=True)
    alt_text = models.CharField(max_length=180, blank=True)
    link_label = models.CharField(max_length=80, blank=True)
    link_url = models.CharField(max_length=400, blank=True)
    sort_order = models.PositiveSmallIntegerField(default=10)
    is_visible = models.BooleanField(default=True)
    class Meta:
        ordering = ["sort_order", "pk"]
    def clean(self):
        if self.link_url and not self.link_url.startswith(("/", "#", "https://", "http://")):
            raise ValidationError({"link_url": "Use a safe internal or https:// link."})
    def __str__(self):
        return self.title or f"Item in {self.section.label}"


class Education(models.Model):
    degree = models.CharField(max_length=170)
    institution = models.CharField(max_length=220)
    concentration = models.CharField(max_length=170, blank=True)
    period = models.CharField(max_length=100, blank=True)
    result = models.CharField(max_length=90, blank=True)
    description = models.TextField(blank=True)
    sort_order = models.PositiveSmallIntegerField(default=10)
    is_visible = models.BooleanField(default=True)
    include_in_cv = models.BooleanField(default=True)
    class Meta:
        ordering = ["sort_order", "pk"]
    def __str__(self):
        return self.degree


class DesignSettings(models.Model):
    """Two themes (draft/live), validated to avoid arbitrary CSS injection."""
    HEX = RegexValidator(r"^#[0-9a-fA-F]{6}$", "Use a six-digit HEX color.")
    FONTS = [("system", "System / Modern"), ("arial", "Arial"), ("verdana", "Verdana"), ("georgia", "Georgia")]
    name = models.CharField(max_length=12, unique=True, choices=[("live", "Published"), ("draft", "Draft")])
    primary_color = models.CharField(max_length=7, default="#55E6D1", validators=[HEX])
    secondary_color = models.CharField(max_length=7, default="#72A8FF", validators=[HEX])
    background_color = models.CharField(max_length=7, default="#081421", validators=[HEX])
    card_color = models.CharField(max_length=7, default="#102339", validators=[HEX])
    background_image = models.ImageField(upload_to="themes/backgrounds/", blank=True, help_text="Optional custom site background; transparent overlay keeps text legible.")
    text_color = models.CharField(max_length=7, default="#EDF6FE", validators=[HEX])
    muted_color = models.CharField(max_length=7, default="#A2B6C8", validators=[HEX])
    font_family = models.CharField(max_length=12, choices=FONTS, default="system")
    button_style = models.CharField(max_length=10, choices=[("rounded", "Rounded"), ("pill", "Pill"), ("square", "Square")], default="rounded")
    border_radius = models.PositiveSmallIntegerField(default=16)
    container_width = models.PositiveSmallIntegerField(default=1200)
    section_spacing = models.PositiveSmallIntegerField(default=78)
    hero_layout = models.CharField(max_length=12, choices=[("split", "Text + Photo"), ("centered", "Centered")], default="split")
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        verbose_name_plural = "Design settings"
    def clean(self):
        errors = {}
        for k, a, b in (("border_radius", 0, 36), ("container_width", 960, 1440), ("section_spacing", 32, 140)):
            if not a <= getattr(self, k) <= b: errors[k] = f"Choose {a}–{b}."
        if errors: raise ValidationError(errors)
    @property
    def css_font(self):
        return {"system": "Inter, system-ui, Arial, sans-serif", "arial": "Arial, Helvetica, sans-serif", "verdana": "Verdana, sans-serif", "georgia": "Georgia, serif"}[self.font_family]
    @property
    def css_button_radius(self):
        return {"rounded": "12px", "pill": "99px", "square": "2px"}[self.button_style]
    def __str__(self):
        return self.name.title() + " Design"


class DesignRevision(models.Model):
    snapshot = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    published_by = models.CharField(max_length=100, blank=True)
    class Meta:
        ordering = ["-created_at", "-pk"]
    def __str__(self):
        return f"Design version {self.pk}"


class CVSettings(models.Model):
    summary_heading = models.CharField(max_length=140, default="Professional Profile")
    summary = models.TextField(default="IT-oriented professional with postgraduate training in ERP, Python and technical support projects.")
    show_dates = models.BooleanField(default=False)
    show_email = models.BooleanField(default=True)
    show_location = models.BooleanField(default=True)
    show_project_links = models.BooleanField(default=True)
    max_projects = models.PositiveSmallIntegerField(default=5)
    accent_color = models.CharField(max_length=7, default="#087F79", validators=[DesignSettings.HEX])
    class Meta:
        verbose_name_plural = "CV settings"
    def __str__(self):
        return "CV configuration"
