from django.db import models
from django.db.models import Q

from accounts.models import PlatformAccount
from tenants.models import Membership, Tenant


def tenants(self):
    return Tenant.objects.for_member(self.pk).filter(
        memberships__account_id=self.pk, memberships__role='owner').order_by('name')


PlatformAccount.tenants = tenants
PlatformAccount.add_to_class('is_active', property(lambda self: self.account_status == 'active'))


class Site(models.Model):
    """One tenant's website. The working draft lives in ``content`` and is freely
    editable; ``published_content`` is an immutable snapshot taken at publish time.
    A template is a reference only: ``content`` is a copy seeded from
    ``sites.templates`` at provisioning, so editing a site or evolving the template
    never touches any other site.
    """
    tenant = models.OneToOneField('tenants.Tenant', on_delete=models.PROTECT, related_name='site')
    template_key = models.SlugField(max_length=64, default='aiec-classic')
    template_version = models.PositiveIntegerField(default=1)
    is_published = models.BooleanField(default=False)
    publication_version = models.PositiveIntegerField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    published_content = models.JSONField(null=True, blank=True)
    # Private migration archive. Never included in owner/public API payloads.
    legacy_content = models.JSONField(null=True, blank=True, editable=False)
    content = models.JSONField(default=dict)
    version = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            # A site is only public when there is a real snapshot behind it.
            models.CheckConstraint(
                check=Q(is_published=False) | Q(published_content__isnull=False),
                name='site_published_has_content',
            ),
            # Publication state can never be toggled without recording what was published.
            models.CheckConstraint(
                check=Q(is_published=False, publication_version__isnull=True, published_at__isnull=True)
                | Q(is_published=True, publication_version__isnull=False, published_at__isnull=False),
                name='site_publication_metadata_consistent',
            ),
        ]

    def public_payload(self):
        """Published, tenant-scoped payload; returns None when nothing is public."""
        if not self.is_published or not self.published_content:
            return None
        return {
            'slug': self.tenant.slug,
            'tenant': self.tenant.name,
            'template': {'key': self.template_key, 'version': self.template_version},
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'content': self.published_content,
        }
