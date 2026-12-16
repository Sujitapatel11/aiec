import re
import secrets

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils.text import slugify
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import Consultancy, ConsultancyDomain, ConsultancyMembership, ConsultancyWebsite
from .tenancy import get_active_membership_for_user

User = get_user_model()


def _membership(request, roles=('owner', 'admin')):
    row = get_active_membership_for_user(
        request.user, request.headers.get('X-Consultancy-ID')
    )
    return row if row and row.role in roles else None


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def provision_consultancy(request):
    """Platform-superuser-only provisioning; deliberately no public self-signup."""
    if not request.user.is_superuser:
        return Response({'error': 'Platform administrator access required.'}, status=403)

    name = str(request.data.get('name') or '').strip()
    slug = slugify(str(request.data.get('slug') or name))[:80].strip('-')
    username = str(request.data.get('owner_username') or '').strip()
    email = str(request.data.get('owner_email') or '').strip().lower()
    password = request.data.get('owner_password') or ''
    if not name or not slug or not username or not email or len(password) < 12:
        return Response({
            'error': 'name, slug, owner_username, owner_email and an owner_password of at least 12 characters are required.'
        }, status=400)
    if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug):
        return Response({'error': 'Invalid consultancy slug.'}, status=400)
    if User.objects.filter(username=username).exists() or User.objects.filter(email__iexact=email).exists():
        return Response({'error': 'Owner username or email is already in use.'}, status=409)

    try:
        with transaction.atomic():
            tenant = Consultancy.objects.create(name=name, slug=slug)
            owner = User.objects.create_user(
                username=username, email=email, password=password,
                is_staff=False, is_superuser=False, is_active=True,
            )
            ConsultancyMembership.objects.create(
                consultancy=tenant, user=owner, role='owner', is_active=True,
            )
            ConsultancyWebsite.objects.create(consultancy=tenant)
    except IntegrityError:
        return Response({'error': 'Consultancy slug or owner identity already exists.'}, status=409)

    return Response({
        'consultancy_id': tenant.pk, 'slug': tenant.slug,
        'owner_user_id': owner.pk, 'message': 'Consultancy provisioned. Configure and verify a domain before publishing.'
    }, status=201)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def manage_consultancy_domains(request):
    membership = _membership(request)
    if not membership:
        return Response({'error': 'Active consultancy owner/admin membership required.'}, status=403)
    tenant = membership.consultancy

    if request.method == 'GET':
        return Response(list(ConsultancyDomain.objects.filter(consultancy=tenant).values(
            'id', 'domain', 'is_verified', 'is_primary', 'created_at'
        )))

    raw_domain = str(request.data.get('domain') or '').strip().lower().rstrip('.')
    if not raw_domain or len(raw_domain) > 253:
        return Response({'error': 'A valid hostname is required.'}, status=400)
    row = ConsultancyDomain(
        consultancy=tenant, domain=raw_domain,
        verification_token=secrets.token_hex(24),
    )
    try:
        row.full_clean()
        row.save()
    except ValidationError as exc:
        return Response({'error': exc.message_dict if hasattr(exc, 'message_dict') else exc.messages}, status=400)
    except IntegrityError:
        return Response({'error': 'This domain is already registered.'}, status=409)

    return Response({
        'id': row.pk, 'domain': row.domain, 'verified': False,
        'dns_txt_record': {'name': '_urminexus.' + row.domain, 'value': 'urminexus-verification=' + row.verification_token},
        'message': 'Add the DNS TXT record, then call the verify endpoint.'
    }, status=201)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def verify_consultancy_domain(request, domain_id):
    membership = _membership(request)
    if not membership:
        return Response({'error': 'Active consultancy owner/admin membership required.'}, status=403)
    try:
        domain = ConsultancyDomain.objects.get(pk=domain_id, consultancy=membership.consultancy)
    except ConsultancyDomain.DoesNotExist:
        return Response({'error': 'Domain not found.'}, status=404)

    try:
        import dns.resolver
        answers = dns.resolver.resolve('_urminexus.' + domain.domain, 'TXT', lifetime=5)
        expected = 'urminexus-verification=' + domain.verification_token
        found = any(
            expected in b''.join(record.strings).decode('utf-8', errors='ignore')
            for record in answers
        )
    except Exception:
        found = False

    if not found:
        return Response({'error': 'Verification TXT record was not found. Keep the domain unpublished and retry after DNS propagation.'}, status=400)
    domain.is_verified = True
    domain.save(update_fields=['is_verified'])
    return Response({'id': domain.pk, 'domain': domain.domain, 'is_verified': True})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def set_primary_consultancy_domain(request, domain_id):
    membership = _membership(request)
    if not membership:
        return Response({'error': 'Active consultancy owner/admin membership required.'}, status=403)
    try:
        with transaction.atomic():
            domain = ConsultancyDomain.objects.select_for_update().get(
                pk=domain_id, consultancy=membership.consultancy, is_verified=True
            )
            ConsultancyDomain.objects.filter(
                consultancy=membership.consultancy, is_primary=True
            ).exclude(pk=domain.pk).update(is_primary=False)
            domain.is_primary = True
            domain.save(update_fields=['is_primary'])
    except ConsultancyDomain.DoesNotExist:
        return Response({'error': 'Verified domain not found.'}, status=404)
    return Response({'id': domain.pk, 'domain': domain.domain, 'is_primary': True})


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def manage_consultancy_website(request):
    membership = _membership(request)
    if not membership:
        return Response({'error': 'Active consultancy owner/admin membership required.'}, status=403)
    website, _ = ConsultancyWebsite.objects.get_or_create(consultancy=membership.consultancy)

    if request.method == 'PATCH':
        allowed = {
            'tagline', 'logo_url', 'primary_color', 'accent_color',
            'contact_email', 'contact_phone', 'city', 'content', 'is_published',
        }
        unknown = set(request.data.keys()) - allowed
        if unknown:
            return Response({'error': 'Unsupported fields.', 'fields': sorted(unknown)}, status=400)
        if 'is_published' in request.data and request.data['is_published']:
            if not membership.consultancy.domains.filter(is_verified=True).exists():
                return Response({'error': 'Verify at least one custom domain before publishing.'}, status=409)
        for key, value in request.data.items():
            setattr(website, key, value)
        try:
            website.full_clean()
            website.save()
        except ValidationError as exc:
            return Response({'error': exc.message_dict if hasattr(exc, 'message_dict') else exc.messages}, status=400)

    return Response({
        'tagline': website.tagline, 'logo_url': website.logo_url,
        'primary_color': website.primary_color, 'accent_color': website.accent_color,
        'contact_email': website.contact_email, 'contact_phone': website.contact_phone,
        'city': website.city, 'content': website.content,
        'is_published': website.is_published,
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def public_consultancy_website(request):
    """Resolve public tenant content only from an exact verified Host header."""
    # A reverse proxy may call the API using its own host. The frontend passes
    # the browser hostname explicitly; it is trusted only if an exact verified
    # domain record exists. Never resolve from an unverified slug or wildcard.
    host = str(request.query_params.get('domain') or request.META.get('HTTP_HOST', '')).split(':', 1)[0].strip('.').lower()
    try:
        domain = ConsultancyDomain.objects.select_related(
            'consultancy', 'consultancy__website'
        ).get(domain=host, is_verified=True, consultancy__is_active=True)
    except ConsultancyDomain.DoesNotExist:
        return Response({'error': 'No published consultancy website is configured for this hostname.'}, status=404)
    try:
        website = domain.consultancy.website
    except ConsultancyWebsite.DoesNotExist:
        return Response({'error': 'Website is not configured.'}, status=404)
    if not website.is_published:
        return Response({'error': 'Website is not published.'}, status=404)
    return Response({
        'consultancy': {'name': domain.consultancy.name, 'slug': domain.consultancy.slug},
        'website': {
            'tagline': website.tagline, 'logo_url': website.logo_url,
            'primary_color': website.primary_color, 'accent_color': website.accent_color,
            'contact_email': website.contact_email, 'contact_phone': website.contact_phone,
            'city': website.city, 'content': website.content,
        },
    })
