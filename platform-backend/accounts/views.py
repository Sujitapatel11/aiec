import logging

from django.conf import settings
from django.contrib.auth import login
from django.db import transaction
from django.http import Http404
from django.middleware.csrf import get_token
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .models import PlatformAccount, AuditEvent
from tenants.models import SlugConflict, WorkspaceConflict
from tenants.services import provision
from .services import (AccountConflict, authenticate_platform, complete_password_reset,
                       complete_verification, issue_action_token, logout_account, record,
                       register_owner)
from nexus.serializers import (LocalResetLinkSerializer, PasswordTokenSerializer,
                               RegisterSerializer, SignInSerializer, TokenSerializer, WorkspaceSerializer)

logger = logging.getLogger('nexus.accounts')


class PublicView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def finalize_response(self, request, response, *args, **kwargs):
        # Supply the double-submit cookie for public auth forms. This does not authenticate
        # the request or trust the token by itself; protected writes also need a session.
        if response.status_code < 400:
            get_token(request._request)
        return super().finalize_response(request, response, *args, **kwargs)


def error(code, message, status_code):
    return Response({'error': {'code': code, 'message': message}}, status=status_code)


def workspace_summary(tenant):
    return {'id': str(tenant.pk), 'name': tenant.name, 'slug': tenant.slug, 'timezone': tenant.timezone}


class RegisterView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'signup'

    def post(self, request):
        data = RegisterSerializer(data=request.data)
        if not data.is_valid():
            return error('invalid_input', 'Enter your email and password to create an account.', 400)
        values = data.validated_data
        try:
            account, created = register_owner(values['email'], values['password'], values['request_key'])
        except ValueError:
            return error('invalid_input', 'Enter a valid email, password and registration request key.', 400)
        except AccountConflict:
            return error('registration_failed', 'Those registration details could not be used. If you already have an account, sign in.', 409)
        return Response({'account': {'email': account.email}, 'created': created}, status=201 if created else 200)


class SignInView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'signin'

    def post(self, request):
        data = SignInSerializer(data=request.data)
        if not data.is_valid():
            return error('invalid_credentials', 'Those credentials could not be used.', 400)
        account = authenticate_platform(data.validated_data['email'], data.validated_data['password'])
        if not account:
            return error('invalid_credentials', 'Those credentials could not be used.', 400)
        login(request._request, account, backend='accounts.authentication.PlatformBackend')
        request._request.session.cycle_key()
        with transaction.atomic():
            record(account, 'account.signed_in')
        return Response({'account': {'email': account.email}, 'workspaces': [workspace_summary(t) for t in account.tenants()]})


class LogoutView(APIView):
    def post(self, request):
        account_id = request._request.session.get('_auth_user_id')
        account = PlatformAccount.objects.platform_only().filter(pk=account_id).first() if account_id else None
        logout_account(account)
        request._request.session.flush()
        return Response({'signed_out': True})


class VerifyEmailView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'recovery'

    def post(self, request):
        data = TokenSerializer(data=request.data)
        if not data.is_valid():
            return error('invalid_token', 'This verification link is invalid or expired. Sign in to request another.', 400)
        account = complete_verification(data.validated_data['token'])
        if not account:
            return error('invalid_token', 'This verification link is invalid or expired. Sign in to request another.', 400)
        return Response({'verified': True, 'email': account.email})


class RecoveryView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'recovery_request'

    def post(self, request):
        # No mail adapter exists: do not issue an un-deliverable token or vary the response.
        return Response({'accepted': True, 'delivery': 'unavailable'}, status=503)


class PasswordResetView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'recovery'

    def post(self, request):
        data = PasswordTokenSerializer(data=request.data)
        if not data.is_valid():
            return error('invalid_token', 'This recovery link is invalid or expired. Request another link.', 400)
        try:
            account = complete_password_reset(data.validated_data['token'], data.validated_data['new_password'])
        except ValueError:
            return error('invalid_password', 'Use 12 or more characters, with a non-common, non-numeric password.', 400)
        if not account:
            return error('invalid_token', 'This recovery link is invalid or expired. Request another link.', 400)
        logout_account(account)
        return Response({'password_updated': True})


class AccountView(APIView):
    def get(self, request):
        account = request.user
        account = PlatformAccount.objects.platform_only().filter(
            pk=account.pk, account_status='active').first()
        if not account:
            raise Http404
        return Response({
            'email': account.email, 'verified': bool(account.email_verified_at),
            'workspaces': [workspace_summary(t) for t in account.tenants()],
            'workspace_creation': 'available' if account.email_verified_at else 'verification_required',
            'delivery': {'verification': 'unavailable', 'recovery': 'unavailable'},
        })


class ActionLinkView(PublicView):
    """Local-only handoff for manual testing. No sending occurs; disabled in shared environments."""
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'reissue'

    def post(self, request):
        # This local fallback must not authenticate through an ordinary platform
        # session. Require the short-lived local credential confirmation handoff.
        if not (settings.DEBUG or settings.TESTING) or settings.MAIL_ENABLED:
            raise Http404
        account_id = request._request.session.get('_local_reset_account')
        if not account_id:
            return error('not_allowed', 'This action is not available for this account.', 403)
        account = PlatformAccount.objects.platform_only().filter(pk=account_id, account_status='active').first()
        if not account:
            return error('not_allowed', 'This action is not available for this account.', 403)
        from django.core.exceptions import ValidationError
        from django.contrib.auth.password_validation import validate_password
        data = LocalResetLinkSerializer(data=request.data)
        if not data.is_valid():
            return error('unavailable', 'No action link can be issued.', 400)
        from .services import email_key
        account = PlatformAccount.objects.platform_only().filter(
            email=email_key(data.validated_data['email']), account_status='active').first()
        result = {'accepted': True, 'delivery': 'not_sent'}
        if account and not account.email_verified_at:
            result['token'] = issue_action_token(account, 'verify')
        elif request._request.session.get('_local_reset_account') == account.pk:
            password = data.validated_data.get('password', '')
            try:
                validate_password(password, user=account)
                valid = isinstance(password, str) and len(password) <= 1024
            except ValidationError:
                valid = False
            # Match the service's full password policy, not only Django's test-mode length check.
            from .services import password_is_strong
            if valid and password_is_strong(password, account.email):
                result['token'] = issue_action_token(account, 'reset')
        return Response(result)


class LocalSignInView(PublicView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'signin'

    def post(self, request):
        if not (settings.DEBUG or settings.TESTING) or settings.MAIL_ENABLED:
            raise Http404
        data = SignInSerializer(data=request.data)
        account = authenticate_platform(data.validated_data.get('email'), data.validated_data.get('password')) if data.is_valid() else None
        if not account:
            return error('invalid_credentials', 'Those credentials could not be used.', 400)
        request._request.session['_local_reset_account'] = account.pk
        if account:
            with transaction.atomic():
                record(account, 'account.local_sign_in')
        return Response({'verified_local_session': True})


class ResendVerificationView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'reissue'

    def post(self, request):
        account = PlatformAccount.objects.platform_only().filter(pk=request.user.pk, account_status='active').first()
        if not account:
            raise Http404
        result = {'delivery': 'not_sent'}
        if settings.DEBUG or settings.TESTING:
            if settings.MAIL_ENABLED:
                return error('unavailable', 'Verification delivery is not available yet.', 503)
            result['token'] = issue_action_token(account, 'verify')
            return Response(result)
        return error('unavailable', 'Verification delivery is not available yet.', 503)


class WorkspaceView(APIView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'signup'

    def post(self, request):
        data = WorkspaceSerializer(data=request.data)
        if not data.is_valid():
            return error('invalid_workspace', 'Check the workspace details.', 400)
        values = data.validated_data
        try:
            workspace, created = provision(
                request.user, None, values['name'], values['slug'], values['timezone'], values['request_key'])
        except SlugConflict as exc:
            return error('slug_conflict', str(exc), 409)
        except WorkspaceConflict as exc:
            return error('workspace_conflict', str(exc), 400)
        except PermissionError:
            return error('not_allowed', 'A workspace cannot be created for this account.', 403)
        return Response({'workspace': workspace_summary(workspace), 'created': created},
                        status=201 if created else 200)
