"""Owner-only Option D dashboard, draft/publish/rollback and live-generated CV."""
from io import BytesIO
from xml.sax.saxutils import escape
from django import forms
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from .models import (Achievement, BlogPost, CodingSolution, ContactMessage, CVSettings,
 DesignRevision, DesignSettings, Education, Experience, HomeSection, Page,
 Project, SiteSettings, SkillGroup, ContentText)

THEME_FIELDS = ('primary_color','secondary_color','background_color','card_color','text_color','muted_color',
 'font_family','button_style','border_radius','container_width','section_spacing','hero_layout','background_image')

class DesignForm(forms.ModelForm):
    class Meta:
        model = DesignSettings
        fields = THEME_FIELDS
        widgets = {key: forms.TextInput(attrs={'type': 'color'}) for key in THEME_FIELDS[:6]}

def theme_values(obj):
    # Names, not FieldFile objects, are JSON-serializable for theme revision snapshots.
    return {key: (getattr(obj,key).name if key == 'background_image' else getattr(obj,key)) for key in THEME_FIELDS}

@staff_member_required
@require_http_methods(['GET','POST'])
def studio(request):
    live, _ = DesignSettings.objects.get_or_create(name='live')
    draft, _ = DesignSettings.objects.get_or_create(name='draft',defaults=theme_values(live))
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'save_theme':
            form = DesignForm(request.POST, request.FILES, instance=draft)
            if form.is_valid():
                form.save(); messages.success(request,'Draft saved; preview it before publishing.')
                return redirect('core:studio')
        elif action == 'publish_theme':
            with transaction.atomic():
                DesignRevision.objects.create(snapshot=theme_values(live),published_by=request.user.get_username())
                for key,value in theme_values(draft).items():setattr(live,key,value)
                live.full_clean();live.save()
            messages.success(request,'Design published; previous live theme saved for rollback.')
            return redirect('core:studio')
        elif action == 'rollback_theme':
            with transaction.atomic():
                rev = DesignRevision.objects.select_for_update().first()
                if rev:
                    for key,value in rev.snapshot.items():
                        setattr(live,key,value);setattr(draft,key,value)
                    live.full_clean();draft.full_clean();live.save();draft.save();rev.delete()
                    messages.success(request,'Previous theme restored.')
                else:messages.warning(request,'No saved theme history.')
            return redirect('core:studio')
        elif action == 'toggle_section':
            sec=HomeSection.objects.filter(pk=request.POST.get('id')).first()
            if sec:
                sec.is_visible=not sec.is_visible;sec.save(update_fields=['is_visible','updated_at'])
                messages.success(request,'Section visibility changed.')
            return redirect('core:studio')
        else:
            messages.error(request,'Unknown action.');return redirect('core:studio')
    else:
        form=DesignForm(instance=draft)
    stats=[('Pages',Page,'admin:core_page_changelist','▤'),('Sections',HomeSection,'admin:core_homesection_changelist','▦'),
           ('Projects',Project,'admin:core_project_changelist','⌘'),('Blog posts',BlogPost,'admin:core_blogpost_changelist','✎'),
           ('Skills',SkillGroup,'admin:core_skillgroup_changelist','✧'),('Messages',ContactMessage,'admin:core_contactmessage_changelist','✉')]
    return render(request,'core/studio.html',{
        'form':form,'metrics':[{'label':label,'count':model.objects.count(),'link':link,'symbol':symbol} for label,model,link,symbol in stats],
        'sections':HomeSection.objects.all(),'revisions':DesignRevision.objects.count(),
        'recent_projects':Project.objects.order_by('-updated_at')[:4],
        'recent_posts':BlogPost.objects.order_by('-updated_at')[:4],
    })

def cv_data():
    cv = CVSettings.objects.first()
    return {'profile':SiteSettings.objects.first(), 'options':cv,
       'experience':Experience.objects.filter(is_visible=True,include_in_cv=True),
       'education':Education.objects.filter(is_visible=True,include_in_cv=True),
       'skills':SkillGroup.objects.filter(is_visible=True,include_in_cv=True),
       'projects':Project.objects.filter(is_published=True,include_in_cv=True)[:cv.max_projects if cv else 5],
       'awards':Achievement.objects.published().order_by('sort_order')[:5]}

def cv_preview(request,style='ats'):
    if style not in ('ats','photo'):style='ats'
    context=cv_data();context.update({'with_photo':style=='photo','style':style})
    return render(request,'core/cv.html',context)

def cv_label(key, fallback):
    value = ContentText.objects.filter(key=key).values_list('text', flat=True).first()
    return fallback if value is None else value


def cv_pdf(request,style='ats'):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, KeepTogether
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from pathlib import Path
    if style not in ('ats','photo'):style='ats'
    c=cv_data(); p=c['profile']; o=c['options']
    font,bold='Helvetica','Helvetica-Bold'
    try:
        normal=next((x for x in [Path('C:/Windows/Fonts/arial.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')] if x.is_file()),None)
        strong=next((x for x in [Path('C:/Windows/Fonts/arialbd.ttf'),Path('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')] if x.is_file()),None)
        if normal and strong:
            if 'PortfolioFont' not in pdfmetrics.getRegisteredFontNames():
                pdfmetrics.registerFont(TTFont('PortfolioFont',str(normal)));pdfmetrics.registerFont(TTFont('PortfolioBold',str(strong)))
            font,bold='PortfolioFont','PortfolioBold'
    except (OSError, ValueError):pass
    accent=colors.HexColor(o.accent_color if o else '#087F79'); buf=BytesIO()
    doc=SimpleDocTemplate(buf,pagesize=A4,leftMargin=18*mm,rightMargin=18*mm,topMargin=17*mm,bottomMargin=16*mm,title='Professional CV')
    styles={
      'name':ParagraphStyle('name',fontName=bold,fontSize=19,leading=24,spaceAfter=5),
      'meta':ParagraphStyle('meta',fontName=font,fontSize=8,leading=12,textColor=colors.HexColor('#526576')),
      'head':ParagraphStyle('head',fontName=bold,fontSize=10,leading=14,spaceBefore=12,spaceAfter=5,textColor=accent),
      'job':ParagraphStyle('job',fontName=bold,fontSize=9.2,leading=14,spaceBefore=5),
      'body':ParagraphStyle('body',fontName=font,fontSize=8.4,leading=12.5,spaceAfter=5),
    }
    def para(value,style='body'):
        return Paragraph(escape(str(value or '')).replace('\n','<br/>'),styles[style])
    content=[];name=p.display_name if p else 'Portfolio';heading=[para(name,'name'),para(p.role_line if p else 'IT Professional','meta')]
    contact=[]
    if p:
        if p.contact_email and (not o or o.show_email):contact.append(p.contact_email)
        if p.location_line and (not o or o.show_location):contact.append(p.location_line)
        if p.github_url:contact.append(p.github_url)
        if p.linkedin_url:contact.append(p.linkedin_url)
    if contact:heading.append(para(' | '.join(contact),'meta'))
    if style=='photo' and p and (p.cv_photo or p.profile_photo):
        try:
            image=p.cv_photo or p.profile_photo
            im=Image(image.path,width=25*mm,height=29*mm,kind='proportional')
            t=Table([[heading,im]],colWidths=[145*mm,25*mm]);t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0)]));content.append(t)
        except (OSError,ValueError):content.extend(heading)
    else:content.extend(heading)
    if o and o.summary:content.extend([para(o.summary_heading,'head'),para(o.summary)])
    if c['experience']:
        content.append(para(cv_label('cv_experience_label','Professional Experience'),'head'))
        for x in c['experience']:
            title=x.job_title+' | '+x.organization
            if o and o.show_dates:title+=' | '+x.date_range
            content.append(KeepTogether([para(title,'job'),para(x.description)]))
    if c['education']:
        content.append(para(cv_label('cv_education_label','Education'),'head'))
        for x in c['education']:
            title=x.degree+' | '+x.institution
            if o and o.show_dates and x.period:title+=' | '+x.period
            content.append(KeepTogether([para(title,'job'),para(' | '.join(filter(None,[x.concentration,x.result,x.description])))]))
    if c['skills']:
        content.append(para(cv_label('cv_skills_label','Technical Skills'),'head'))
        for x in c['skills']:content.append(para(x.title+': '+x.skills))
    if c['projects']:
        content.append(para(cv_label('cv_projects_label','Selected Projects'),'head'))
        for x in c['projects']:
            suffix=' | '+x.github_url if (o and o.show_project_links and x.github_url) else ''
            content.append(KeepTogether([para(x.title,'job'),para(x.summary+suffix)]))
    if c['awards']:
        content.append(para(cv_label('cv_awards_label','Awards & Certificates'),'head'))
        for x in c['awards']:content.append(para(x.title+' | '+x.issuer))
    def footer(canvas,doc):
        canvas.setFont(font,8);canvas.setFillColor(colors.HexColor('#85909b'))
        canvas.drawRightString(A4[0]-18*mm,10*mm,f'Page {doc.page}')
    doc.build(content,onFirstPage=footer,onLaterPages=footer)
    result=HttpResponse(buf.getvalue(),content_type='application/pdf')
    result['Content-Disposition']=f'attachment; filename="asjad-portfolio-cv-{style}.pdf"'
    return result
