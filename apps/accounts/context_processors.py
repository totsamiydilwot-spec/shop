from .models import SiteSettings


def site_settings(request):
    """Inject site-wide settings into every template context."""
    return {
        'site_settings': SiteSettings.get_settings()
    }
