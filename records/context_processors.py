from django.conf import settings


def feature_flags(request):
    """Make FEATURES and the current version label available in every template."""
    return {
        "FEATURES": settings.FEATURES,
        "HEALTHWALLET_VERSION": settings.HEALTHWALLET_VERSION,
        "ENHANCED": settings.ENHANCED,
    }
