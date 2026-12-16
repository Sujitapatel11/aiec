from urllib.parse import urlsplit

from django.db import DatabaseError


class VerifiedTenantCorsMiddleware:
    """
    Add CORS permission only for an exact, verified, active tenant primary domain.
    Never reflect arbitrary Origin values and never allow credentialed CORS.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        return self.get_response(request)

    def process_response(self, request, response):
        origin = request.headers.get('Origin', '')
        try:
            parsed = urlsplit(origin)
            if (
                parsed.scheme not in ('http', 'https')
                or not parsed.hostname
                or parsed.username
                or parsed.password
                or parsed.path not in ('', '/')
                or parsed.query
                or parsed.fragment
                or (parsed.port and parsed.port not in (80, 443))
            ):
                return response

            host = parsed.hostname.lower().rstrip('.')
            from .models import ConsultancyDomain
            allowed = ConsultancyDomain.objects.filter(
                domain=host,
                is_verified=True,
                is_primary=True,
                consultancy__is_active=True,
            ).exists()
        except (ValueError, DatabaseError):
            allowed = False

        if allowed:
            response['Access-Control-Allow-Origin'] = origin
            response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Authorization, Content-Type, X-Consultancy-ID, X-CSRFToken'
            response['Access-Control-Max-Age'] = '600'
            response['Vary'] = ', '.join(filter(None, [response.get('Vary', ''), 'Origin']))
            # Intentionally omit Access-Control-Allow-Credentials.
        return response
