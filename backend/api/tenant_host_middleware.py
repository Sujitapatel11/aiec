from django.db import DatabaseError


class VerifiedConsultancyHostMiddleware:
    """
    Permit a custom Host only when it is an exact, verified, active tenant domain.
    Existing ALLOWED_HOSTS rules continue to govern every other hostname.
    Place this immediately before CommonMiddleware.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        raw_host = request.META.get('HTTP_HOST', '')
        hostname = raw_host.rsplit(':', 1)[0].strip('.').lower()
        if hostname:
            try:
                from .models import ConsultancyDomain
                allowed = ConsultancyDomain.objects.filter(
                    domain=hostname,
                    is_verified=True,
                    is_primary=True,
                    consultancy__is_active=True,
                ).exists()
            except DatabaseError:
                allowed = False
            if allowed:
                # CommonMiddleware and downstream Django code call get_host().
                # Override only after exact DB verification, never from a slug
                # or query parameter.
                request.get_host = lambda: raw_host
        return self.get_response(request)
