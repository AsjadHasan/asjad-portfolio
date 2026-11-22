from .models import ContentText, DesignSettings, NavigationLink, Page, SiteSettings

def website_content(request):
    preview = bool(getattr(request.user, 'is_staff', False) and request.GET.get('preview') == '1')
    theme, _ = DesignSettings.objects.get_or_create(name='draft' if preview else 'live')
    return {
        'site_settings': SiteSettings.objects.first(),
        'design': theme, 'is_preview': preview,
        'ui': dict(ContentText.objects.values_list('key', 'text')),
        'nav_header': NavigationLink.objects.filter(is_visible=True, placement__in=['header', 'both']),
        'nav_footer': NavigationLink.objects.filter(is_visible=True, placement__in=['footer', 'both']),
        'dynamic_pages': Page.objects.published().filter(show_in_navigation=True).order_by('menu_order'),
        'custom_nav_links': NavigationLink.objects.filter(is_visible=True),
    }
