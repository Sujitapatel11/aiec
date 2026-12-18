import hashlib
from urllib.parse import urlsplit
import re
import secrets

from django.conf import settings
from django.contrib.auth.hashers import check_password
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.signing import TimestampSigner
from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare

from .models import PlatformAccount, ActionToken, AuditEvent

class AccountConflict(Exception):
    pass


def token_digest(secret):
    return hashlib.sha256(secret.encode('utf-8')).hexdigest()


def email_key(email):
    if not isinstance(email, str) or len(email) > 254:
        return None
    email = email.strip().lower()
    # Conservative ASCII email policy avoids Unicode normalization aliases.
    if not re.fullmatch(r'[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}', email):
        return None
    return email


def issue_action_token(account, action, now=None):
    now = now or timezone.now()
    value = TimestampSigner(salt=f'urminexus-{action}').sign(secrets.token_urlsafe(32))
    with transaction.atomic():
        ActionToken.objects.filter(account=account, action=action).delete()
        ActionToken.objects.create(account=account, action=action, digest=token_digest(value),
                                   expires_at=now + timezone.timedelta(seconds=settings.TOKEN_MAX_AGE))
    return value


def use_action_token(secret, action, now=None):
    if not isinstance(secret, str) or not secret or len(secret) > 256:
        return None
    now = now or timezone.now()
    digest = token_digest(secret)
    with transaction.atomic():
        token = ActionToken.objects.select_for_update().select_related('account').filter(
            action=action, digest__isnull=False, expires_at__gt=now).first()
        if not token or not constant_time_compare(token.digest, digest):
            return None
        account = token.account
        # Locking and deleting by the matched token prevents simultaneous reuse.
        ActionToken.objects.filter(pk=token.pk).delete()
        return account


def account_for_session(account_id):
    return PlatformAccount.objects.platform_only().filter(pk=account_id, account_status='active').first()


def logout_account(account):
    """Invalidate every current session for this identity on explicit sign-out."""
    from django.contrib.sessions.models import Session
    if account is not None:
        for session in Session.objects.filter(expire_date__gt=timezone.now()).iterator():
            if session.get_decoded().get('_auth_user_id') == str(account.pk):
                session.delete()


def password_is_strong(password, email=None):
    if not isinstance(password, str) or not 12 <= len(password) <= 1024:
        return False
    try:
        validate_password(password, user=PlatformAccount(email=email or ''))
    except ValidationError:
        return False
    return True


def register_owner(email, password, idempotency_key):
    """At most one account per normalized email and per creation key. Lost responses can be retried
    with the same key and matching credentials; this never proves that a new account was created."""
    normalized = email_key(email)
    if normalized is None:
        raise ValueError('Enter a valid email address.')
    if not isinstance(idempotency_key, str) or not 16 <= len(idempotency_key) <= 128 or not re.fullmatch(r'[A-Za-z0-9_-]+', idempotency_key):
        raise ValueError('This registration request needs a valid request key.')
    if not isinstance(password, str) or not password or len(password) > 1024:
        raise ValueError('Enter a password.')
    if not password_is_strong(password, normalized):
        raise ValueError('Use 12 or more characters, with a non-common, non-numeric password.')
    key_digest = token_digest('registration:' + idempotency_key)
    existing = PlatformAccount.objects.platform_only().filter(registration_key_digest=key_digest).first()
    if existing:
        if (constant_time_compare(existing.email, normalized)
                and existing.check_password(password)):
            return existing, False
        raise AccountConflict('A request key cannot be reused for different details.')
    candidate = PlatformAccount(email=normalized)
    candidate.set_password(password)
    try:
        with transaction.atomic():
            # A matching retry is checked against committed state. A second identity
            # with the same key is a conflict, never an account lookup by email.
            existing = PlatformAccount.objects.platform_only().filter(registration_key_digest=key_digest).first()
            if existing:
                if (constant_time_compare(existing.email, normalized)
                        and constant_time_compare(existing.password, candidate.password)):
                    return existing, False
                raise AccountConflict('A request key cannot be reused for different details.')
            if PlatformAccount.objects.filter(email=normalized).exists():
                raise AccountConflict('Registration details could not be used.')
            account = PlatformAccount.objects.create(email=normalized, password=candidate.password,
                                                     registration_key_digest=key_digest)
            record(account, 'account.registered')
            return account, True
    except Exception as exc:
        from django.db import IntegrityError
        if isinstance(exc, AccountConflict):
            raise
        if not isinstance(exc, IntegrityError):
            raise
        existing = PlatformAccount.objects.platform_only().filter(registration_key_digest=key_digest).first()
        if (existing and constant_time_compare(existing.email, normalized)
                and existing.check_password(password)):
            return existing, False
        raise AccountConflict('Registration details could not be used.') from exc


def complete_verification(secret):
    with transaction.atomic():
        account = use_action_token(secret, 'verify')
        if not account:
            return None
        account = PlatformAccount.objects.platform_only().select_for_update().get(pk=account.pk)
        if not account.is_active:
            return None
        if not account.email_verified_at:
            account.email_verified_at = timezone.now()
            account.save(update_fields=['email_verified_at'])
            record(account, 'account.verified')
        return account


def complete_password_reset(secret, new_password):
    if not password_is_strong(new_password):
        raise ValueError('Use 12 or more characters, with a non-common, non-numeric password.')
    with transaction.atomic():
        account = use_action_token(secret, 'reset')
        if not account:
            return None
        account = PlatformAccount.objects.platform_only().select_for_update().get(pk=account.pk)
        if not account.is_active:
            return None
        account.set_password(new_password)
        account.save(update_fields=['password'])
        ActionToken.objects.filter(account=account, action='reset').delete()
        record(account, 'account.password_reset')
        return account


def authenticate_platform(email, password):
    """One generic failure for unknown, invalid, unverified or disabled credentials."""
    normalized = email_key(email)
    if not isinstance(password, str) or len(password) > 1024:
        return None
    # Unknown, malformed and legacy identities take the same PBKDF2-only path.
    account = PlatformAccount.objects.platform_only().filter(email=normalized).first() if normalized else None
    from django.contrib.auth.hashers import PBKDF2PasswordHasher
    if not account or not account.password.startswith(('pbkdf2_sha256$', 'pbkdf2_sha1$')):
        # Always use real PBKDF2 in test and production, never Django's fast test hash.
        hasher = PBKDF2PasswordHasher()
        dummy = hasher.encode(secrets.token_urlsafe(24), hasher.salt())
        check_password(password, dummy)
        return None
    valid = account.check_password(password)
    if not valid or not account.is_active or not account.email_verified_at:
        return None
    account.last_login = timezone.now()
    account.save(update_fields=['last_login'])
    return account


def record(account, action, tenant=None, outcome='ok'):
    AuditEvent.objects.create(account=account, tenant=tenant, action=action, outcome=outcome)


def safe_origin(value):
    """Allow only explicitly configured bare origins for post-sign-in navigation."""
    if not isinstance(value, str) or not value or len(value) > 512:
        return ''
    candidate = urlsplit(value)
    try:
        port = candidate.port
    except ValueError:
        return ''
    if candidate.scheme not in {'http', 'https'} or not candidate.hostname or candidate.username or candidate.password:
        return ''
    origin = f'{candidate.scheme}://{candidate.netloc}'.rstrip('/')
    if origin != value.rstrip('/'):
        return ''
    return origin if origin in {settings.PLATFORM_FRONTEND_URL, ''} else ''
