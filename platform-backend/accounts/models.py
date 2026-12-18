from django.contrib.auth.hashers import check_password, make_password
from django.db import models


class AccountQuerySet(models.QuerySet):
    def platform_only(self):
        return self.filter(platform_identity=True, is_staff=False, is_superuser=False)


class PlatformAccount(models.Model):
    """Platform identity only; legacy AIEC User rows and their groups are not identities here."""
    email = models.EmailField(max_length=254, unique=True)
    registration_key_digest = models.CharField(max_length=64, unique=True, null=True, blank=True, editable=False)
    password = models.CharField(max_length=256)
    last_login = models.DateTimeField(null=True, blank=True)
    email_verified_at = models.DateTimeField(null=True, blank=True)
    account_status = models.CharField(max_length=16, choices=[
        ('active', 'Active'), ('suspended', 'Suspended'), ('deactivated', 'Deactivated'),
    ], default='active')
    platform_identity = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    date_joined = models.DateTimeField(auto_now_add=True)

    objects = AccountQuerySet.as_manager()

    REQUIRED_FIELDS = []
    USERNAME_FIELD = 'email'
    EMAIL_FIELD = 'email'
    is_anonymous = False
    is_authenticated = True
    is_active = property(lambda self: self.account_status == 'active')
    is_platform_operator = property(lambda self: False)

    def __str__(self):
        return self.email

    def set_password(self, raw_password):
        self.password = make_password(raw_password)
        if not check_password(raw_password, self.password):
            raise ValueError('Password hashing failed')

    def check_password(self, raw_password):
        def setter(password):
            self.set_password(password)
            type(self).objects.filter(pk=self.pk).update(password=self.password)
        return check_password(raw_password, self.password, setter)

    def get_username(self):
        return self.email

    def get_session_auth_hash(self):
        from django.utils.crypto import salted_hmac
        return salted_hmac('urminexus-account-password', self.password).hexdigest()


class ActionToken(models.Model):
    """Only a digest is retained; one row per action/account so reissue invalidates old links."""
    account = models.ForeignKey(PlatformAccount, on_delete=models.CASCADE, related_name='tokens')
    action = models.CharField(max_length=20, choices=[('verify', 'Verify'), ('reset', 'Reset')])
    digest = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=['account', 'action'], name='one_action_token_per_account')]


class AuditEvent(models.Model):
    """Safe, minimal event record; never contains credentials, tokens, or draft content."""
    account = models.ForeignKey(PlatformAccount, on_delete=models.PROTECT, related_name='audit_events')
    tenant = models.ForeignKey('tenants.Tenant', null=True, blank=True, on_delete=models.PROTECT, related_name='audit_events')
    action = models.CharField(max_length=40)
    outcome = models.CharField(max_length=20, default='ok')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-id']
        indexes = [models.Index(fields=['account', '-id'], name='account_audit_order')]
