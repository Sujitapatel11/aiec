from django.db import transaction
from django.utils import timezone
import re
import uuid

from accounts.models import AuditEvent, PlatformAccount
from .models import Tenant, Membership, ProvisionRequest
from sites.models import Site
from sites.templates import DEFAULT_TEMPLATE_KEY, seed_content, template_for


def owned_workspace(account, workspace_id):
    """Select only a membership of the authenticated account. The URL is a lookup key, not authority."""
    try:
        pk = uuid.UUID(str(workspace_id)) if not isinstance(workspace_id, bool) else None
    except ValueError:
        return None
    return (Tenant.objects.for_member(account.pk, pk).filter(
        memberships__account_id=account.pk, memberships__role='owner').first()
        if pk else None)


def valid_workspace_name(value):
    return isinstance(value, str) and 2 <= len(value.strip()) <= 120 and not any(ord(c) < 32 for c in value)


def valid_slug(value):
    return isinstance(value, str) and bool(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{1,46}[a-z0-9])', value)) and '--' not in value


def provision(account, workspace_id, display_name, slug, timezone_name, key):
    """Serialize one owner's provisioning with the caller's request key. Returns a tuple
    (workspace, created). Repeated same-key calls return the committed workspace. A failed
    transaction commits nothing, including partial workspace or slug reservations."""
    from django.conf import settings
    from .models import SlugConflict, WorkspaceConflict
    from django.db import IntegrityError
    try:
        key = uuid.UUID(str(key))
    except (ValueError, TypeError, AttributeError):
        raise WorkspaceConflict('A valid workspace creation key is required.')
    if not isinstance(display_name, str) or not isinstance(slug, str):
        raise WorkspaceConflict('Check the workspace details.')
    if (workspace_id is not None and owned_workspace(account, workspace_id) is None):
        raise PermissionError('Workspace is not available.')
    display_name = display_name.strip()
    if not valid_workspace_name(display_name) or not valid_slug(slug) or timezone_name not in settings.TIME_ZONES:
        raise WorkspaceConflict('Check the workspace details.')
    try:
        with transaction.atomic():
            # Serialize against the identity row, not an absent slug.
            account = PlatformAccount.objects.platform_only().select_for_update().get(pk=account.pk)
            if not account.is_active or not account.email_verified_at:
                raise PermissionError('Account unavailable.')
            intent = ProvisionRequest.objects.select_for_update().filter(account=account).first()
            if intent and not intent.tenant_id:
                # An incomplete intent must not be discarded or recorded as completed
                # until workspace creation is reconciled and has a committed tenant.
                raise WorkspaceConflict('This creation attempt needs recovery. Reload your workspace.')
            workspace = Tenant.objects.owned_by(account.pk).first()
            if intent and workspace and workspace.pk == intent.tenant_id:
                return workspace, False
            if workspace:
                return workspace, False
            if Membership.objects.filter(account=account).exists():
                raise PermissionError('Existing membership cannot be used to provision another owner workspace.')
            if Tenant.objects.filter(slug=slug).exists():
                raise SlugConflict('This website address is already taken.')
            tenant = Tenant.objects.create(name=display_name, slug=slug, timezone=timezone_name)
            Membership.objects.create(tenant=tenant, account=account, role='owner')
            template = template_for(DEFAULT_TEMPLATE_KEY)
            Site.objects.create(
                tenant=tenant,
                template_key=template['key'],
                template_version=template['version'],
                # A fresh, tenant-owned copy of the AIEC-style master template. The
                # site is independent: later template changes never rewrite it.
                content=seed_content(template['key'], display_name, template['version']),
            )
            ProvisionRequest.objects.create(account=account, tenant=tenant, key=key, completed_at=timezone.now())
            AuditEvent.objects.create(account=account, tenant=tenant, action='workspace.provisioned')
            return tenant, True
    except IntegrityError as exc:
        existing = Tenant.objects.owned_by(account.pk).first()
        if existing:
            return existing, False
        if Tenant.objects.filter(slug=slug).exists():
            raise SlugConflict('This website address is already taken.') from exc
        raise WorkspaceConflict('The workspace could not be confirmed. Retry with the same request.') from exc
