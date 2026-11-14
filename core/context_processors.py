from django.conf import settings


def site(request):
    """Values every template can use, like {{ SITE_NAME }}."""
    return {
        "SITE_NAME": settings.SITE_NAME,
        "SITE_TAGLINE": settings.SITE_TAGLINE,
        "CONTACT_EMAIL": settings.CONTACT_EMAIL,
    }
