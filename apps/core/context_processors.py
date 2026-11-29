from django.conf import settings

DEFAULT_SITE_URL = 'https://vesnauz.onrender.com'


def site(request):
    site_url = getattr(settings, 'SITE_URL', DEFAULT_SITE_URL) or DEFAULT_SITE_URL
    return {'site_url': site_url.rstrip('/')}
