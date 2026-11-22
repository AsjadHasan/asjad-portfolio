"""Idempotent setup for the new English-first portfolio (never overwrites user changes)."""
from django.core.management.base import BaseCommand
from core.models import (SiteSettings,CVSettings,DesignSettings,ContentText,HomeSection,
 SectionItem,NavigationLink,SkillGroup,Experience,Education,Project,Achievement)
from core.services import theme_values

TEXTS = {
 'General':{
  'site_brand':'ASJAD / DEV','site_title':'ASJAD / DEV — Portfolio','seo_description':'Asjad Hasan — IT support, Python development, ERP and practical portfolio projects.',
  'skip_link':'Skip to main content','nav_label':'Main navigation','footer_nav_label':'Footer navigation','theme_toggle':'Toggle website theme',
  'copyright':'All rights reserved.','preview_note':'STAFF PREVIEW — Draft theme and unpublished sections','photo_hint':'Add your professional portrait from CMS Admin',
  'filter_all':'All Projects','filter_support':'IT Support','filter_python':'Python','filter_erp':'ERP','filter_web':'Web Development',
  'project_more':'View case study','project_git':'View on GitHub','projects_empty':'Projects will appear once you publish them from Admin.',
  'skills_empty':'Manage your technical skills from the CMS.','education_empty':'Education entries are managed from the CMS.',
  'blog_empty':'Articles will appear as soon as they are published.','journey_empty':'Your career timeline is editable in the CMS.',
  'cv_view':'View CV','cv_download':'Download CV','blog_more':'Read article','blog_all':'View all articles',
  'contact_name':'Your name','contact_email':'Email address','contact_message':'Your message','contact_send':'Send message',
  'contact_help':'Your message is stored privately in this website database.',
  'contact_intro':'An IT opportunity, a project idea or simply a conversation? I would love to hear from you.',
  'contact_error':'Please review your information and try again.',
  'hero_projects':'View Projects','hero_cv':'View & Download CV','github_label':'GitHub','linkedin_label':'LinkedIn',
 },
}
EXTRA_COPY = {'back_home': 'Back to home', 'list_eyebrow': 'LEARNING • BUILDING • EXPLORING', 'search_label': 'Search', 'search_placeholder': 'Search by title or topic…', 'search_button': 'Search', 'travel_category': 'Life journal', 'read_story': 'Read story', 'empty_collection_title': 'No published entries yet.', 'empty_collection_description': 'Create your first entry from Admin and publish it.', 'page_previous': 'Previous', 'page_next': 'Next', 'page_label': 'Page', 'page_of': 'of', 'back_collection': 'Back to collection', 'travel_label': 'LIFE & TRAVEL', 'tags_label': 'Tags', 'topics_label': 'Topics', 'problem_heading': 'Problem', 'solution_heading': 'Solution', 'explanation_heading': 'Explanation', 'view_code': 'View code on GitHub', 'custom_page_eyebrow': 'CUSTOM PAGE', 'open_link': 'Open link', 'empty_page': 'This page has no published blocks yet.', 'back_projects': 'Back to projects', 'project_label': 'PROJECT', 'live_demo': 'Live demo', 'case_study': 'CASE STUDY', 'project_overview_eyebrow': 'THE OVERVIEW', 'about_project': 'About this project', 'at_a_glance': 'AT A GLANCE', 'category_label': 'Category', 'tools_label': 'Tools & technology', 'key_features': 'Key features', 'all_projects': 'All projects', 'connect_link': 'Let us connect', 'awards_eyebrow': 'MILESTONES & LEARNING', 'awards_heading': 'Awards & Certificates', 'awards_intro': 'Recognitions, trainings and certificates along the journey.', 'verify_label': 'Verify', 'view_pdf': 'View PDF', 'awards_empty': 'No published achievements yet.', 'awards_empty_body': 'You can add awards and certificates from Admin.', 'blog_list_heading': 'Blog & Learning', 'blog_list_intro': 'Technical articles, tutorials and a running learning journal.', 'coding_list_heading': 'Coding Lab', 'coding_list_intro': 'Programming problems, working solutions and lessons learned.', 'travel_list_heading': 'Life & Travel Journal', 'travel_list_intro': 'Travel stories and meaningful moments away from the keyboard.', 'contact_success': 'Thanks for reaching out! Your message has been saved.', 'about_focus': 'Learning • Building • Solving', 'about_detail': 'Practical technology with a people-first mindset', 'contact_heading': 'Have something in mind?'}

SECTIONS = [
 ('hero','Hero / Introduction','HELLO, WORLD! I AM ASJAD HASAN','I make tech work.','And make it human.','IT support, Python development and ERP knowledge — building practical solutions that put people first.',0,2),
 ('about','About Me','ABOUT ME','The person behind','the code.','A little more about the background, motivations and work behind the projects.',10,2),
 ('projects','Featured Projects','FEATURED PROJECTS','Things I have','built.','A collection of hands-on tools, real learning and practical technical projects.',20,3),
 ('skills','Technical Skills','SKILLS','My technical','toolbox.','Tools and approaches I use to solve problems and keep learning.',30,3),
 ('journey','Experience','MY JOURNEY','Experience &','growth.','The roles that shaped my approach to teamwork, technical work and service.',40,1),
 ('education','Education','EDUCATION','My academic','foundation.','Formal studies in computer science, information technology and ERP.',50,2),
 ('articles','Latest Articles','LATEST BLOG POSTS','Learning in','public.','Insights, tutorials, notes and experiences worth sharing.',60,3),
 ('cv','My CV','MY CV','A clearer picture of','my experience.','View an automatically generated CV based on the latest portfolio data.',70,2),
 ('contact','Contact','GET IN TOUCH','Let us','connect.','Interested in working together or have a question?',80,2),
]

class Command(BaseCommand):
 help='Populate one complete English-first portfolio CMS without overwriting existing entries.'
 def handle(self,*args,**kwargs):
  SiteSettings.objects.get_or_create(pk=1,defaults={
   'display_name':'Asjad Hasan','role_line':'IT Support • Python • ERP / SAP',
   'github_url':'https://github.com/AsjadHasan','linkedin_url':'https://www.linkedin.com/in/asjadhasanjim/',
   'about_intro':'I am a technology-focused professional based in Japan with a passion for IT support, practical programming and solving everyday technical problems.',
   'about_background':'I completed my MSc in Information Technology (ERP concentration) at Kyoto College of Graduate Studies for Informatics, following a BSc in Computer Science and Engineering.',
   'about_focus':'I build hands-on Windows support and Python automation projects, while drawing on my operational and production technology experience.',
  })
  CVSettings.objects.get_or_create(pk=1)
  live,_=DesignSettings.objects.get_or_create(name='live')
  DesignSettings.objects.get_or_create(name='draft',defaults=theme_values(live))
  for group,entries in TEXTS.items():
   for key,value in entries.items():ContentText.objects.get_or_create(key=key,defaults={'group':group,'text':value})
  for key,value in EXTRA_COPY.items():
   ContentText.objects.get_or_create(key=key,defaults={'group':'Page Labels','text':value})
  for key,label,eyebrow,heading,highlight,desc,order,cols in SECTIONS:
   HomeSection.objects.get_or_create(key=key,defaults={'label':label,'eyebrow':eyebrow,'heading':heading,'highlight':highlight,
      'description':desc,'sort_order':order,'columns':cols})
  hero=HomeSection.objects.get(key='hero')
  for n,(title,subtitle,icon) in enumerate([('IT Support','Systems & Troubleshooting','⌘'),('Python','Automation & Development','</>'),('ERP / SAP','Business Systems','◈'),('MSc IT','ERP Concentration','✧')]):
   SectionItem.objects.get_or_create(section=hero,item_type='stat',title=title,defaults={'subtitle':subtitle,'icon':icon,'sort_order':n*10})
  links=[('Home','/#home','header',False,0),('About','/#about','header',False,10),('Projects','/#projects','header',False,20),
         ('Blog','/blog/','header',False,30),('Contact','/#contact','header',False,40),('Let\'s Talk','/#contact','header',True,50),
         ('Home','/#home','footer',False,0),('Projects','/#projects','footer',False,20),('Blog','/blog/','footer',False,30),('Contact','/#contact','footer',False,40)]
  for label,url,placement,cta,order in links:
   NavigationLink.objects.get_or_create(label=label,url=url,placement=placement,defaults={'is_cta':cta,'sort_order':order})
  for n,(degree,school,concentration,result) in enumerate([
   ('Master of Science in Information Technology','Kyoto College of Graduate Studies for Informatics','ERP','GPA 3.92/4.00 · Excellent Student Award'),
   ('Bachelor of Science in Computer Science and Engineering','IUBAT – International University of Business Agriculture and Technology','Computer Science and Engineering','GPA 3.37/4.00')]):
   Education.objects.get_or_create(degree=degree,institution=school,defaults={'concentration':concentration,'result':result,'sort_order':n*10})
  jobs=[('Production Technology Engineer','K-TECH Co., Ltd. (dispatch: Churitsu Electric Co., Ltd.)','Jul 2026 – Present','Support production operations, equipment setup, assembly and inspection, quality checks, maintenance observations, and team-based Kaizen.',True),
        ('Teaching Assistant — Programming','Kyoto College of Graduate Studies for Informatics','During MSc studies','Assisted students with Python Programming, Fundamentals of Computer Programming and programming exercises.',True),
        ('Floor In-charge','Hilton Kyoto','Oct 2024 – Sep 2025','Coordinated housekeeping tasks for two floors, supported a team of approximately 15 staff and maintained quality standards.',False)]
  for n,(title,org,dates,desc,include) in enumerate(jobs):
   Experience.objects.get_or_create(job_title=title,organization=org,defaults={'date_range':dates,'description':desc,'sort_order':n*10,'include_in_cv':include})
  skills=[('IT Support & Windows','Troubleshooting Windows systems and desktop support workflows.','Windows 11, Hardware Checks, DNS, DHCP, TCP/IP, PowerShell','⌘'),
          ('Python & Web','Automation, object-oriented programming and Django fundamentals.','Python, Django, SQL, HTML, CSS, Git','</>'),
          ('ERP & SAP','Graduate training in ERP processes and business systems.','SAP S/4HANA, SAP Fiori, ERP, ABAP Basics','◈')]
  for n,(title,description,badges,icon) in enumerate(skills):
   SkillGroup.objects.get_or_create(title=title,defaults={'description':description,'skills':badges,'symbol':icon,'sort_order':n*10})
  projects=[('windows-it-support-toolkit','Windows IT Support Toolkit','support','Python toolkit for Windows system information, RAM, disk and network checks.','Python, Windows 11, CLI','https://github.com/AsjadHasan/windows-it-support-toolkit'),
    ('python-system-admin-toolkit','Python System Administration Toolkit','python','Python-based system inspection and automated ZIP backup practice.','Python, ZIP, Automation','https://github.com/AsjadHasan/python-system-admin-toolkit'),
    ('windows-desktop-support-lab','Windows Desktop Support Lab','support','Hands-on Windows services, event logs, system information and troubleshooting practice.','Windows, PowerShell, Support','https://github.com/AsjadHasan/windows-desktop-support-lab'),
    ('active-directory-helpdesk-simulator','Active Directory Helpdesk Simulator','support','Python OOP simulation for user accounts, password resets, groups and audit logs.','Python, OOP, Helpdesk','https://github.com/AsjadHasan/active-directory-helpdesk-simulator'),
    ('windows-network-troubleshooting-lab','Windows Network Troubleshooting Lab','support','Practice DNS, ping, traceroute and TCP connectivity checks.','TCP/IP, DNS, Networking','https://github.com/AsjadHasan/windows-network-troubleshooting-lab'),
    ('video-content-sharing-platform','Video Content Sharing Platform','web','Django-based learning project for video content sharing features.','Django, Python, Web','https://github.com/AsjadHasan/video-content-sharing-platform')]
  for n,(slug,title,cat,summary,tech,github) in enumerate(projects):
   Project.objects.get_or_create(slug=slug,defaults={'title':title,'category':cat,'summary':summary,
     'description':summary,'technologies':tech,'github_url':github,'sort_order':n*10,'include_in_cv':n<5})
  self.stdout.write(self.style.SUCCESS('Portfolio CMS demo content created. Edit anything from /admin/ or /studio/.'))
