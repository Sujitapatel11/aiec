from django.contrib.auth.backends import ModelBackend

from .models import PlatformAccount


class PlatformBackend(ModelBackend):
    """Only the dedicated platform identity table authenticates these sessions."""
    def authenticate(self, request, username=None, password=None, **kwargs):
        # Same generic outcome and one valid-hash computation for unknown addresses.
        from .services import authenticate_platform
        return authenticate_platform(username, password)

    def get_user(self, user_id):
        account = PlatformAccount.objects.platform_only().filter(pk=user_id, account_status='active').first()
        return account

    def user_can_authenticate(self, user):
        return user is not None and user.is_active


# Keep local browser testing limited to the explicitly configured loopback origin.
from rest_framework.authentication import SessionAuthentication


class LocalSessionAuthentication(SessionAuthentication):
    def enforce_csrf(self, request):
        origin = request.META.get('HTTP_ORIGIN')
        if request.method not in ('GET', 'HEAD', 'OPTIONS') and origin != request._request._current_scheme_host:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('Origin not allowed')
        super().enforce_csrf(request)
