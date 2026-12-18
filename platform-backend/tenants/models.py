import uuid

from django.db import models


class SlugConflict(Exception):
    pass


class WorkspaceConflict(Exception):
    pass


class TenantQuerySet(models.QuerySet):
    def for_member(self, account_id, workspace_id=None):
        qs = self.filter(memberships__account_id=account_id, memberships__status='active', status='active')
        return qs.filter(pk=workspace_id) if workspace_id is not None else qs

    def owned_by(self, account_id):
        return self.filter(memberships__account_id=account_id, memberships__role='owner',
                           memberships__status='active', status='active')


class Tenant(models.Model):
    """Opaque internal PK; no special consultancy row, customer data or AIEC import."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=48, unique=True)
    timezone = models.CharField(max_length=64, default='UTC')
    status = models.CharField(max_length=16, choices=[
        ('active', 'Active'), ('suspended', 'Suspended'), ('deactivated', 'Deactivated'),
    ], default='active', db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = TenantQuerySet.as_manager()


class Membership(models.Model):
    tenant = models.ForeignKey(Tenant, on_delete=models.PROTECT, related_name='memberships')
    account = models.ForeignKey('accounts.PlatformAccount', on_delete=models.PROTECT, related_name='memberships')
    role = models.CharField(max_length=16, choices=[('owner', 'Owner')], default='owner')
    status = models.CharField(max_length=16, choices=[
        ('active', 'Active'), ('suspended', 'Suspended'), ('revoked', 'Revoked'),
    ], default='active')

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['tenant', 'account'], name='one_membership_per_tenant_account'),
            models.CheckConstraint(check=models.Q(role='owner'), name='phase4_membership_owner_only'),
        ]
        indexes = [models.Index(fields=['account', 'status', 'role'], name='active_member_scope')]


class ProvisionRequest(models.Model):
    """Persist the intent to create one private workspace; no slug reservation without a committed tenant."""
    account = models.OneToOneField('accounts.PlatformAccount', on_delete=models.PROTECT, related_name='provision_request')
    key = models.UUIDField(unique=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    tenant = models.ForeignKey(Tenant, null=True, blank=True, on_delete=models.PROTECT, related_name='provision_requests')

    class Meta:
        constraints = [models.CheckConstraint(
            check=models.Q(tenant__isnull=False, completed_at__isnull=False) | models.Q(tenant__isnull=True, completed_at__isnull=True),
            name='provision_request_atomic_completion')]
