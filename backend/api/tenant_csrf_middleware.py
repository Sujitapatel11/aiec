from urllib.parse import urlsplit

from django.db import DatabaseError
from django.middleware.csrf import CsrfViewMiddleware

from .models import ConsultancyDomain


class VerifiedTenantCsrfViewMiddleware(CsrfViewMiddleware):
    """
    Permit cross-origin unsafe requests only from an exact verified primary
    tenant domain over HTTPS. All other decisions remain Django's defaults.
    """

    def _origin_verified(self, request):
        if super()._origin_verified(request):
            return True

        origin = request.META.get('HTTP_ORIGIN', '')
        try:
            parsed = urlsplit(origin)
            port = parsed.port
            if (
                parsed.scheme != 'https'
                or not parsed.hostname
                or parsed.username
                or parsed.password
                or parsed.path not in ('', '/')
                or parsed.query
                or parsed.fragment
                or (port is not None and port != 443)
            ):
                return False
            return ConsultancyDomain.objects.filter(
                domain=parsed.hostname.lower().rstrip('.'),
                is_verified=True,
                is_primary=True,
                consultancy__is_active=True,
            ).exists()
        except (ValueError, DatabaseError):
            return False
