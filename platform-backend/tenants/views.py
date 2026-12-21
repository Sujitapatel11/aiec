import copy
import json
from pathlib import Path
import secrets

from django.conf import settings
from django.db import transaction
from django.http import HttpResponse, JsonResponse
from django.template import Context, Engine
from django.utils import timezone
from django.views.decorators.http import require_GET
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.views import error, workspace_summary
from sites.models import Site
from sites.templates import (DEFAULT_TEMPLATE_KEY, template_for, public_templates, validate_content, normalise)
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


# ---------------------------------------------------------------------------
# Builder / site serialisation
# ---------------------------------------------------------------------------

def site_summary(site):
    """Return a private draft and explicit publication state; no secrets or other tenant data."""
    content = site.content
    return {
        'published': bool(site.is_published),
        'publication_state': 'published' if site.is_published else 'draft',
        'version': site.version,
        'publication_version': site.publication_version,
        'published_at': site.published_at.isoformat() if site.published_at else None,
        'publication_enabled': bool(settings.SITE_PUBLIC_ENABLED),
        'template': {'key': site.template_key, 'version': site.template_version},
        'brand': {'name': content['brand']['name']},
        'home': {'headline': content['hero']['title'], 'summary': content['hero']['subtitle']},
        'content': content,
        'setup': {
            'template': bool(site.template_key),
            'brand': bool(content['brand']['name'].strip()),
            'publish': bool(site.is_published),
        },
        'preview': {'available': True},
        # Link fields accept HTTPS URLs only, not uploads, embedding, or arbitrary code.
        'builder': {'templates': 'available', 'media': 'links_only', 'colors': 'available'},
    }


class TemplateCatalogueView(APIView):
    """Authenticated catalogue of platform-owned, neutral template definitions."""
    def get(self, request):
        return Response({'default': DEFAULT_TEMPLATE_KEY, 'templates': public_templates()})


class WorkspaceOverviewView(APIView):
    def get(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        site = Site.objects.get(tenant_id=workspace.pk)
        return Response({'workspace': workspace_summary(workspace), 'site': site_summary(site),
                         'operations': {'crm': 'unavailable'}})


class SiteDraftView(APIView):
    """Read and save the full draft document.

    ``content`` is an allow-listed document (theme, brand, nav, sections). The
    allow-list rejects unknown keys, invalid colours and oversized payloads
    with the specific reason. ``version`` is the optimistic lock. The draft is
    never published until an explicit publish action.
    """

    def get(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        return Response(site_summary(Site.objects.get(tenant_id=workspace.pk)))

    def put(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        body = request.data
        if not isinstance(body, dict):
            return error('invalid_site', 'Send the draft as a JSON object.', 400)
        # Preserve the existing starter-copy API while enforcing the same tenant,
        # validation and optimistic-lock boundaries as the full builder.
        if set(body) == {'version', 'brand_name', 'headline', 'summary'}:
            content = copy.deepcopy(workspace.site.content)
            content['brand']['name'] = body['brand_name']
            content['hero']['title'] = body['headline']
            content['hero']['subtitle'] = body['summary']
            body = {'version': body['version'], 'content': content}
        unknown = set(body).difference({'version', 'content'})
        if unknown:
            return error('invalid_site', 'Unknown field: ' + ', '.join(sorted(unknown)), 400)
        if 'version' not in body or not isinstance(body['version'], int) or isinstance(body['version'], bool) \
                or body['version'] < 0:
            return error('invalid_site', 'A draft version is required.', 400)
        if 'content' not in body:
            return error('invalid_site', 'A draft content document is required.', 400)
        content = body['content']
        if not isinstance(content, dict):
            return error('invalid_site', 'A draft content document is required.', 400)
        content = dict(content)
        requested_template_key = content.get('template_key', workspace.site.template_key)
        requested_template_version = content.get('template_version', workspace.site.template_version)
        if not isinstance(requested_template_key, str) or type(requested_template_version) is not int:
            return error('invalid_site', 'Choose an available website template.', 400)
        try:
            template = template_for(requested_template_key, requested_template_version)
        except (KeyError, LookupError):
            return error('invalid_site', 'Choose an available website template version.', 400)
        content.pop('template_key', None)
        content.pop('template_version', None)
        problems = validate_content(content)
        if problems:
            response = error('invalid_site', problems[0], 400)
            response.data['error']['fields'] = problems[:20]
            return response
        content = normalise(content, template_key=template['key'], version=template['version'])
        content['template_key'] = template['key']
        content['template_version'] = template['version']
        if len(json.dumps(content, ensure_ascii=False).encode('utf-8')) > settings.SITE_DRAFT_MAX_BYTES:
            return error('draft_too_large', 'This draft exceeds the supported size.', 400)
        with transaction.atomic():
            site = Site.objects.select_for_update().get(tenant_id=workspace.pk)
            if site.version != body['version']:
                return error('draft_conflict', 'This draft changed in another session. Reload to see the saved version.', 409)
            site.content = content
            site.template_key = template['key']
            site.template_version = template['version']
            site.version += 1
            site.save(update_fields=['content', 'template_key', 'template_version', 'version'])
        return Response(site_summary(site))


class SitePreviewView(APIView):
    """Authenticated, tenant-scoped preview of the *draft* (no publish needed).
    Renderers only see this tenant's content; nothing is written."""

    def get(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        site = Site.objects.get(tenant_id=workspace.pk)
        return Response({'workspace': workspace_summary(workspace), 'slug': workspace.slug,
                         'template': {'key': site.template_key, 'version': site.template_version},
                         'draft': True, 'content': site.content})


class SitePublishView(APIView):
    """Publish the current draft as an immutable snapshot, or unpublish it.

    Publishing copies ``content`` into ``published_content`` and records the
    draft version and time. Later draft edits do not change what is public;
    the next publish is what updates the public site. Unpublishing clears the
    snapshot so the public address stops resolving.
    """

    def post(self, request, workspace_id):
        workspace = select_workspace(request, workspace_id)
        if not isinstance(request.data, dict) or set(request.data) != {'action'}:
            return error('invalid_action', 'Send only the action to perform.', 400)
        action = request.data.get('action')
        if action not in ('publish', 'unpublish'):
            return error('invalid_action', 'Send action "publish" or "unpublish".', 400)
        if action == 'publish' and not settings.SITE_PUBLIC_ENABLED:
            return error('publication_unavailable', 'Public website hosting is not enabled for this deployment. Your draft is unchanged.', 503)
        with transaction.atomic():
            site = Site.objects.select_for_update().get(tenant_id=workspace.pk)
            if action == 'publish':
                content = copy.deepcopy(site.content)
                content.pop('template_key', None)
                content.pop('template_version', None)
                problems = validate_content(content)
                if not content.get('brand', {}).get('name', '').strip():
                    problems.append('brand.name: a website name is required before publishing')
                if problems:
                    response = error('invalid_site', problems[0], 400)
                    response.data['error']['fields'] = problems[:20]
                    return response
                try:
                    template_for(site.template_key, site.template_version)
                except (KeyError, LookupError):
                    return error('invalid_site', 'This draft references an unavailable template.', 400)
                site.published_content = content
                site.published_at = timezone.now()
                site.publication_version = site.version
                site.is_published = True
                site.save(update_fields=['published_content', 'published_at', 'publication_version', 'is_published'])
            else:
                site.is_published = False
                site.published_content = None
                site.published_at = None
                site.publication_version = None
                site.save(update_fields=['is_published', 'published_content', 'published_at', 'publication_version'])
        return Response({
            'site': site_summary(site),
            'public_url': (f'/sites/{workspace.slug}/'
                           if site.is_published and settings.SITE_PUBLIC_ENABLED else None),
        })


class PublicSiteView(APIView):
    """The tenant's public website, resolved by slug. Only a published snapshot
    is returned; an unpublished or unknown slug is a plain 404. No session,
    no cross-tenant query: the slug selects exactly one tenant's site."""

    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request, slug):
        if not settings.SITE_PUBLIC_ENABLED or request.method != 'GET':
            return error('not_found', 'This website is not available.', 404)
        if not valid_slug(slug):
            return error('not_found', 'This website is not available.', 404)
        tenant = Tenant.objects.filter(slug=slug, status='active').first()
        if tenant is None:
            return error('not_found', 'This website is not available.', 404)
        site = Site.objects.filter(tenant=tenant).first()
        payload = site.public_payload() if site else None
        if payload is None:
            return error('not_found', 'This website is not available.', 404)
        response = Response(payload)
        # Never leave a previously published snapshot in a shared cache after unpublish.
        response['Cache-Control'] = 'no-store'
        response['Content-Security-Policy'] = "default-src 'none'; frame-ancestors 'none'"
        return response


class PublicSitesIndexView(APIView):
    """Published sites index; empty when public hosting has not been enabled."""
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_classes = []

    def get(self, request):
        if not settings.SITE_PUBLIC_ENABLED:
            return Response({'sites': []})
        tenants = Tenant.objects.filter(status='active', site__is_published=True).order_by('slug')
        return Response({'sites': [{'slug': tenant.slug, 'name': tenant.name} for tenant in tenants]})


@require_GET
def public_site_page(request, slug):
    """Anonymous HTML renderer: only this active tenant's validated published snapshot."""
    site = None
    if settings.SITE_PUBLIC_ENABLED and valid_slug(slug):
        site = Site.objects.filter(tenant__slug=slug, tenant__status='active', is_published=True).first()
    payload = site.public_payload() if site else None
    if payload is None or validate_content(payload['content']):
        response = HttpResponse('This website is not available.', status=404, content_type='text/plain')
        response['X-Robots-Tag'] = 'noindex'
    else:
        nonce = secrets.token_urlsafe(24)
        source = Path(__file__).with_name('public_site.html').read_text(encoding='utf-8')
        template = Engine(debug=False, autoescape=True).from_string(source)
        response = HttpResponse(template.render(Context({'c': payload['content'], 'nonce': nonce})), content_type='text/html')
        response['Content-Security-Policy'] = ("default-src 'none'; "
            f"style-src 'nonce-{nonce}'; img-src https:; base-uri 'none'; "
            "frame-ancestors 'none'; form-action 'none'")
    response['Cache-Control'] = 'no-store'
    response['X-Content-Type-Options'] = 'nosniff'
    response['Referrer-Policy'] = 'no-referrer'
    return response
