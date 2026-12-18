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
    tenant = models.OneToOneField('tenants.Tenant', on_delete=models.PROTECT, related_name='site')
    is_published = models.BooleanField(default=False)
    publication_state = models.CharField(max_length=24, default='unavailable')
    content = models.JSONField(default=dict)
    version = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [models.CheckConstraint(check=Q(is_published=False), name='site_publication_not_implemented')]
