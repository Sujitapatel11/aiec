from django.db import DatabaseError
from django.http.request import split_domain_port


class VerifiedConsultancyHostMiddleware:
    """
    Allow a custom hostname only after an exact verified-domain lookup.
    Malformed authorities and non-standard ports are never trusted.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        raw_host = request.META.get('HTTP_HOST', '')
        domain, port = split_domain_port(raw_host)
        domain = (domain or '').lower().rstrip('.')

        # Custom tenant domains are served on the platform's standard HTTP(S)
        # ports. Never accept arbitrary authority suffixes or malformed ports.
        if domain and port in (None, '80', '443'):
            try:
                from .models import ConsultancyDomain
                allowed = ConsultancyDomain.objects.filter(
                    domain=domain,
                    is_verified=True,
                    is_primary=True,
                    consultancy__is_active=True,
                ).exists()
            except DatabaseError:
                allowed = False

            if allowed:
                # Django's ALLOWED_HOSTS is static, while verified tenant
                # domains are dynamic. Override get_host only after the exact
                # database ownership check; expose the normalized hostname,
                # not an untrusted raw authority string.
                request.META['HTTP_HOST'] = domain
                request.get_host = lambda: domain

        return self.get_response(request)
