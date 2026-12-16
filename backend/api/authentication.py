from datetime import timedelta

from django.conf import settings
from django.utils import timezone
from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ExpiringTokenAuthentication(TokenAuthentication):
    """DRF token authentication with server-enforced absolute token lifetime."""

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        lifetime = timedelta(
            seconds=getattr(settings, "AUTH_TOKEN_TTL_SECONDS", 43200)
        )
        if timezone.now() - token.created >= lifetime:
            token.delete()
            raise AuthenticationFailed("Authentication token has expired.")
        return user, token
