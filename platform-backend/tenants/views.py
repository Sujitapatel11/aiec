from django.conf import settings
from django.db import transaction
from django.http import JsonResponse
from django.views.decorators.http import require_GET
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import error, workspace_summary
from sites.models import Site
from .models import Tenant
from .services import owned_workspace, valid_slug


@require_GET
def health(request):
    return JsonResponse({'service': 'urminexus-platform', 'version': '0.1'})


class PublicAvailabilityView(APIView):
    """Minimal public locator; never returns workspace details or uses the caller's session."""
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        slug = request.query_params.get('slug')
        if not valid_slug(slug):
            return error('invalid_slug', 'Use 3–48 lowercase letters, digits and single hyphens.', 400)
        available = not Tenant.objects.filter(slug=slug).exists()
        return Response({'slug': slug, 'available': available,
                         'suggestions': [f'{slug}-consultancy', f'{slug}-education'] if not available else []})


class AvailabilityView(APIView):
    def get(self, request, workspace_id):
        select_workspace(request, workspace_id)
        slug = request.query_params.get('slug')
        if not valid_slug(slug):
            return error('invalid_slug', 'Use 3–48 lowercase letters, digits and single hyphens.', 400)
        # Always read authoritative availability; no client-side availability claim grants a reservation.
        available = not Tenant.objects.filter(slug=slug).exists()
        return Response({'slug': slug, 'available': available,
                         'suggestions': [f'{slug}-consultancy', f'{slug}-education'] if not available else []})


def select_workspace(request, workspace_id):
    workspace = owned_workspace(request.user, workspace_id)
    if workspace is None:
        # The URL is only a locator; do not disclose whether an inaccessible ID exists.
        raise PermissionDenied('This workspace is not available for this account.')
    if not workspace.memberships.filter(account=request.user, status='active', role='owner').exists():
        raise PermissionDenied('This workspace is not available for this account.')
    return workspace


def site_summary(site):
    return {
        'publication_state': 'unavailable', 'published': False, 'version': site.version,
        'brand': {'name': site.content['brand']['name']},
        'home': {k: site.content['home'].get(k, '') for k in ('headline', 'summary')},
        'setup': site.content['setup'],
        'preview': {'available': False},
        'builder': {'templates': 'unavailable', 'media': 'unavailable', 'colors': 'unavailable'},
    }


class WorkspaceOverviewView(APIView):
    def get(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        site = Site.objects.get(tenant_id=workspace.pk)
        return Response({'workspace': workspace_summary(workspace), 'site': site_summary(site),
                         'operations': {'crm': 'unavailable'}})


class SiteDraftView(APIView):
    """Only the simple editable copy fields are implemented. Never accepts an arbitrary
    layout, HTML, media URL or publication state from the browser."""
    def get(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        return Response(site_summary(Site.objects.get(tenant_id=workspace.pk)))

    def put(self, request, workspace_id):
        from nexus.serializers import SiteSerializer
        workspace = select_workspace(request, workspace_id)
        data = SiteSerializer(data=request.data)
        if not data.is_valid():
            return error('invalid_site', 'Check the draft fields.', 400)
        values = data.validated_data
        with transaction.atomic():
            site = Site.objects.select_for_update().get(tenant_id=workspace.pk)
            if site.version != values['version']:
                return error('draft_conflict', 'This draft changed in another session. Reload to see the saved version.', 409)
            content = dict(site.content)
            content['brand'] = {'name': values['brand_name'].strip()}
            content['home'] = {'headline': values['headline'].strip(), 'summary': values['summary'].strip()}
            content['setup'] = dict(content['setup'], brand=bool(content['brand']['name']))
            import json
            if len(json.dumps(content)) > settings.SITE_DRAFT_MAX_BYTES:
                return error('draft_too_large', 'This draft exceeds the supported size.', 400)
            site.content = content
            site.version += 1
            site.save(update_fields=['content', 'version'])
        return Response(site_summary(site))
