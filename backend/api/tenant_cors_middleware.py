from urllib.parse import urlsplit

from django.db import DatabaseError
from django.http import HttpResponse
from django.utils.cache import patch_vary_headers
from django.utils.deprecation import MiddlewareMixin

from .models import ConsultancyDomain


class VerifiedTenantCorsMiddleware(MiddlewareMixin):
    """
    Allow browser access only from an exact verified, active tenant primary
    domain. Tenant frontends use bearer tokens; credentialed CORS is disabled.
    """

    def _verified_origin(self, request):
        origin = request.headers.get('Origin', '')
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
                return None
            host = parsed.hostname.lower().rstrip('.')
            if ConsultancyDomain.objects.filter(
                domain=host,
                is_verified=True,
                is_primary=True,
                consultancy__is_active=True,
            ).exists():
                return origin
        except (ValueError, DatabaseError):
            return None
        return None

    def _apply_headers(self, request, response, origin):
        response['Access-Control-Allow-Origin'] = origin
        response['Access-Control-Allow-Methods'] = 'GET, POST, PUT, PATCH, DELETE, OPTIONS'
        response['Access-Control-Allow-Headers'] = 'Authorization, Content-Type, X-Consultancy-ID, X-CSRFToken'
        response['Access-Control-Max-Age'] = '600'
        patch_vary_headers(response, ('Origin',))
        # Deliberately omit Access-Control-Allow-Credentials.
        return response

    def process_request(self, request):
        origin = self._verified_origin(request)
        if not origin:
            return None
        # django-cors-headers only knows static configured origins. Handle
        # verified tenant-domain preflight here so it returns 2xx with the
        # exact dynamic allow-list headers instead of falling through to 405.
        if (
            request.method == 'OPTIONS'
            and request.headers.get('Access-Control-Request-Method')
        ):
            return self._apply_headers(request, HttpResponse(status=204), origin)
        return None

    def process_response(self, request, response):
        origin = self._verified_origin(request)
        if origin:
            return self._apply_headers(request, response, origin)
        return response
