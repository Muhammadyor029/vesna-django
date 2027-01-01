from django.conf import settings


def account_site(request):
    return {"account_site_url": settings.VESNA_PUBLIC_SITE}
