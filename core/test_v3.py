"""Regression checks for the newly rebuilt CMS, theme and live CV features."""
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse
from .models import ContentText, DesignRevision, DesignSettings, Education, HomeSection, NavigationLink, SectionItem, SiteSettings

class FullCMSV3Tests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command('seed_portfolio', verbosity=0)

    def test_seed_provides_editable_home_and_navigation(self):
        self.assertTrue(HomeSection.objects.filter(key='hero').exists())
        self.assertTrue(ContentText.objects.filter(key='hero_projects').exists())
        response = self.client.get(reverse('core:home'))
        self.assertContains(response, 'I make tech work.')
        self.assertContains(response, 'View Projects')

    def test_every_header_menu_label_can_be_changed(self):
        link = NavigationLink.objects.filter(label='Projects', placement='header').first()
        link.label = 'My Work'
        link.save()
        self.assertContains(self.client.get(reverse('core:home')), 'My Work')

    def test_hero_text_changes_without_template_edit(self):
        hero = HomeSection.objects.get(key='hero')
        hero.heading = 'A completely new heading controlled by Admin'
        hero.save()
        self.assertContains(self.client.get(reverse('core:home')), hero.heading)

    def test_draft_section_hidden_publicly_but_visible_in_staff_preview(self):
        hero = HomeSection.objects.get(key='hero')
        hero.is_published = False
        hero.save()
        self.assertNotContains(self.client.get(reverse('core:home')), 'I make tech work.')
        user = get_user_model().objects.create_superuser('tester','tester@example.com','example-password-123')
        self.client.force_login(user)
        self.assertContains(self.client.get(reverse('core:home')+'?preview=1'),'I make tech work.')

    def test_extra_no_code_section_renders(self):
        section=HomeSection.objects.create(key='volunteering',label='Volunteering',heading='My Community Work')
        SectionItem.objects.create(section=section,title='Mentoring',body='Supporting learners')
        response=self.client.get(reverse('core:home'))
        self.assertContains(response, 'My Community Work')
        self.assertContains(response, 'Supporting learners')

    def test_theme_validation_rejects_unsafe_color(self):
        obj=DesignSettings(name='unsafe',primary_color='red;evil')
        with self.assertRaises(ValidationError): obj.full_clean()

    def test_staff_only_studio(self):
        response=self.client.get(reverse('core:studio'))
        self.assertEqual(response.status_code,302)
        user=get_user_model().objects.create_superuser('tester2','tester2@example.com','example-password-123')
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('core:studio')).status_code,200)

    def test_draft_theme_publish_and_rollback(self):
        user=get_user_model().objects.create_superuser('tester3','tester3@example.com','example-password-123')
        self.client.force_login(user)
        draft=DesignSettings.objects.get(name='draft')
        draft.primary_color='#E75480';draft.save()
        self.client.post(reverse('core:studio'),{'action':'publish_theme'})
        self.assertEqual(DesignSettings.objects.get(name='live').primary_color,'#E75480')
        self.assertEqual(DesignRevision.objects.count(),1)
        self.client.post(reverse('core:studio'),{'action':'rollback_theme'})
        self.assertEqual(DesignSettings.objects.get(name='live').primary_color,'#55E6D1')

    def test_cv_picks_up_current_profile_and_education(self):
        profile=SiteSettings.objects.first()
        profile.display_name='A New Name'
        profile.save()
        html=self.client.get(reverse('core:cv'))
        self.assertContains(html,'A New Name')
        self.assertContains(html,'Master of Science in Information Technology')

    def test_pdf_can_generate_without_uploaded_photo(self):
        for style in ('ats','photo'):
            response=self.client.get(reverse('core:cv_pdf',kwargs={'style':style}))
            self.assertEqual(response.status_code,200)
            self.assertTrue(response.content.startswith(b'%PDF'))
