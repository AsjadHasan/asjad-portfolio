"""Idempotent sample data: verified experience and editable technical skill groups."""
from django.core.management.base import BaseCommand
from core.models import Experience, SiteSettings, SkillGroup


class Command(BaseCommand):
    """Create portfolio essentials without overwriting edits."""
    help = "Create editable homepage defaults. Existing records will not be changed."

    def handle(self, *args, **options):
        SiteSettings.objects.get_or_create(pk=1)
        skills = [
            ("IT Support & Systems", "Windows troubleshooting, system diagnostics, and support workflows.", "Windows, IT Helpdesk, Diagnostics, System Tools", "⌘"),
            ("Programming & Web", "Python scripts, small applications, and responsive web development.", "Python, Django, HTML, CSS, JavaScript, SQL", "</>"),
            ("ERP & Business Systems", "Graduate-level ERP knowledge and familiarity with SAP tools and processes.", "SAP S/4HANA, SAP Fiori, ERP, ABAP Basics", "▦"),
        ]
        for i, (title, description, badges, symbol) in enumerate(skills):
            SkillGroup.objects.get_or_create(title=title, defaults={
                "description": description, "skills": badges, "symbol": symbol, "sort_order": i,
            })
        experience = [
            ("Production Technology Engineer", "K-TECH Co., Ltd.", "Engineering / production", "Jun 2026 – Present", "Production assembly and inspection, with attention to quality and operational consistency."),
            ("Teaching Assistant — Programming", "Kyoto College of Graduate Studies for Informatics", "Teaching Assistant", "During MSc studies", "Supported students in Python Programming and Fundamentals of Computer Programming."),
            ("Floor In-charge", "Hilton Kyoto", "Part-time", "Oct 2024 – Sep 2025", "Coordinated a housekeeping team of approximately 15 staff, supported quality inspections and guest service operations."),
        ]
        for i, (job_title, organization, employment_type, date_range, description) in enumerate(experience):
            Experience.objects.get_or_create(job_title=job_title, organization=organization, defaults={
                "employment_type": employment_type, "date_range": date_range, "description": description,
                "sort_order": i,
            })
        self.stdout.write(self.style.SUCCESS("Homepage content created (existing edits were preserved)."))
