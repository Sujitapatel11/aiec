import secrets
from urllib.parse import urlsplit

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils.text import slugify
from django.views.decorators.cache import never_cache
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import (Consultancy, ConsultancyDomain, ConsultancyMembership, ConsultancyWebsite,
                    Plan, Subscription, SubscriptionEvent)
from .tenancy import get_active_membership_for_user

User = get_user_model()


from rest_framework.throttling import AnonRateThrottle


class ConsultancySignupThrottle(AnonRateThrottle):
    scope = 'consultancy_signup'


def _membership(request, roles=('owner', 'admin')):
    row = get_active_membership_for_user(request.user, request.headers.get('X-Consultancy-ID'))
    return row if row and row.role in roles else None


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def provision_consultancy(request):
    """Controlled platform-admin provisioning; no unauthenticated public signup."""
    if not request.user.is_superuser:
        return Response({'error': 'Platform administrator access required.'}, status=403)
    name = str(request.data.get('name') or '').strip()
    slug = slugify(str(request.data.get('slug') or name))[:80].strip('-')
    username = str(request.data.get('owner_username') or '').strip()
    email = str(request.data.get('owner_email') or '').strip().lower()
    password = request.data.get('owner_password') or ''
    if not name or not slug or not username or not email or not password:
        return Response({'error': 'name, slug, owner_username, owner_email and owner_password are required.'}, status=400)
    try:
        validate_password(password)
    except ValidationError as exc:
        return Response({'error': exc.messages}, status=400)
    if User.objects.filter(username=username).exists() or User.objects.filter(email__iexact=email).exists():
        return Response({'error': 'Owner username or email is already in use.'}, status=409)
    try:
        with transaction.atomic():
            tenant = Consultancy.objects.create(name=name, slug=slug)
            owner = User.objects.create_user(username=username, email=email, password=password)
            ConsultancyMembership.objects.create(consultancy=tenant, user=owner, role='owner', is_active=True)
            ConsultancyWebsite.objects.create(consultancy=tenant)
    except IntegrityError:
        return Response({'error': 'Consultancy slug or owner identity already exists.'}, status=409)
    return Response({
        'consultancy_id': tenant.pk, 'slug': tenant.slug, 'owner_user_id': owner.pk,
        'message': 'Consultancy provisioned. Configure and verify a domain before publishing.'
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
    row = ConsultancyDomain(consultancy=tenant, domain=raw_domain, verification_token=secrets.token_hex(24))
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
        expected = ('urminexus-verification=' + domain.verification_token).encode()
        found = any(expected in b''.join(record.strings) for record in answers)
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
        allowed = {'tagline', 'logo_url', 'primary_color', 'accent_color', 'contact_email', 'contact_phone', 'city', 'content', 'is_published'}
        unknown = set(request.data.keys()) - allowed
        if unknown:
            return Response({'error': 'Unsupported fields.', 'fields': sorted(unknown)}, status=400)
        # Every active consultancy receives a public UrmiNexus path URL at /site/<slug>/.
        # Custom domains remain optional; they are an upgrade, not a publish prerequisite.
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
        'city': website.city, 'content': website.content, 'is_published': website.is_published,
        'public_url': '/site/' + membership.consultancy.slug + '/',
        'consultancy': {'name': membership.consultancy.name, 'slug': membership.consultancy.slug},
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def preview_consultancy_website(request):
    """Return the active tenant's draft website to its authenticated owner/admin."""
    membership = _membership(request)
    if not membership:
        return Response({'error': 'Active consultancy owner/admin membership required.'}, status=403)
    website, _ = ConsultancyWebsite.objects.get_or_create(consultancy=membership.consultancy)
    return Response({
        'consultancy': {'name': membership.consultancy.name, 'slug': membership.consultancy.slug},
        'website': {
            'tagline': website.tagline, 'logo_url': website.logo_url,
            'primary_color': website.primary_color, 'accent_color': website.accent_color,
            'contact_email': website.contact_email, 'contact_phone': website.contact_phone,
            'city': website.city, 'content': website.content,
        },
    })


@never_cache
@api_view(['GET'])
@permission_classes([AllowAny])
def public_consultancy_website(request):
    """Serve a published tenant by its public UrmiNexus slug URL or verified custom domain."""
    slug = str(request.query_params.get('slug') or '').strip().lower()
    if slug:
        # The slug is a public locator only. It never grants access to CRM or draft data.
        try:
            consultancy = Consultancy.objects.select_related('website').get(
                slug=slug, is_active=True, website__is_published=True
            )
        except Consultancy.DoesNotExist:
            return Response({'error': 'No published consultancy website was found.'}, status=404)
        website = consultancy.website
        return Response({
            'consultancy': {'name': consultancy.name, 'slug': consultancy.slug},
            'website': {
                'tagline': website.tagline, 'logo_url': website.logo_url,
                'primary_color': website.primary_color, 'accent_color': website.accent_color,
                'contact_email': website.contact_email, 'contact_phone': website.contact_phone,
                'city': website.city, 'content': website.content,
            },
        })

    # Custom-domain requests resolve only from the browser Origin (or same-origin Host).
    origin = request.headers.get('Origin', '')
    host = ''
    if origin:
        try:
            parsed = urlsplit(origin)
            origin_port = parsed.port
            if (
                parsed.scheme in ('http', 'https')
                and parsed.hostname
                and not parsed.username
                and not parsed.password
                and parsed.path in ('', '/')
                and not parsed.query
                and not parsed.fragment
                and (not origin_port or origin_port in (80, 443))
            ):
                host = parsed.hostname.lower().rstrip('.')
        except ValueError:
            host = ''
    else:
        try:
            host = request.get_host().split(':', 1)[0].strip('.').lower()
        except Exception:
            host = ''
    if not host:
        return Response({'error': 'A valid tenant website origin is required.'}, status=400)
    try:
        domain = ConsultancyDomain.objects.select_related('consultancy', 'consultancy__website').get(
            domain=host, is_verified=True, is_primary=True, consultancy__is_active=True
        )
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


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([ConsultancySignupThrottle])
def request_consultancy_workspace(request):
    """Create an active trial workspace with a starter website draft."""
    from django.core.validators import validate_email

    name = str(request.data.get('consultancy_name') or '').strip()
    owner_name = str(request.data.get('owner_name') or '').strip()
    email = str(request.data.get('email') or '').strip().lower()
    username = str(request.data.get('username') or '').strip()
    password = request.data.get('password') or ''
    consent = request.data.get('consent') is True
    plan_key = str(request.data.get('plan_key') or 'free').strip().lower()
    selected_plan = Plan.objects.filter(key=plan_key, is_active=True).first()
    if selected_plan is None:
        return Response({'error': 'Selected plan is not available. Please choose a listed plan.'}, status=400)
    plan_key = str(request.data.get('plan_key') or 'free').strip().lower()
    selected_plan = Plan.objects.filter(key=plan_key, is_active=True).first()
    if selected_plan is None:
        return Response({'error': 'Selected plan is not available. Please choose a listed plan.'}, status=400)
    if not all((name, owner_name, email, username, password)) or not consent:
        return Response({'error': 'All fields and consent are required.'}, status=400)
    if len(name) > 200 or len(owner_name) > 150 or len(username) > 150:
        return Response({'error': 'One or more fields exceed the allowed length.'}, status=400)
    try:
        validate_email(email)
        validate_password(password)
    except ValidationError as exc:
        return Response({'error': exc.messages}, status=400)
    if User.objects.filter(email__iexact=email).exists() or User.objects.filter(username__iexact=username).exists():
        return Response({'error': 'This email or username is already registered.'}, status=409)

    base_slug = slugify(name)[:70].strip('-')
    if not base_slug:
        return Response({'error': 'Choose a valid consultancy name.'}, status=400)
    slug = base_slug
    suffix = 2
    while Consultancy.objects.filter(slug=slug).exists():
        slug = f'{base_slug[:76]}-{suffix}'
        suffix += 1
        if suffix > 1000:
            return Response({'error': 'Unable to reserve a workspace name. Try again.'}, status=503)

    try:
        with transaction.atomic():
            tenant = Consultancy.objects.create(name=name, slug=slug, is_active=True)
            owner = User.objects.create_user(
                username=username, email=email, password=password,
                first_name=owner_name[:150], is_active=True,
            )
            ConsultancyMembership.objects.create(
                consultancy=tenant, user=owner, role='owner', is_active=True,
            )
            subscription_status = 'active' if selected_plan.monthly_price == 0 else 'pending_payment'
            subscription = Subscription.objects.create(consultancy=tenant, plan=selected_plan, status=subscription_status)
            SubscriptionEvent.objects.create(subscription=subscription, event_type='plan_selected', source='signup',
                metadata={'plan_key': selected_plan.key, 'currency': selected_plan.currency,
                          'monthly_price': str(selected_plan.monthly_price)})
            ConsultancyWebsite.objects.create(consultancy=tenant, is_published=False, content={
                'template': 'education-consultancy',
                'hero_title': f'Your future starts with {name}',
                'hero_description': 'Personal guidance for your international education journey.',
                'highlight_title': 'Plan your next step with confidence',
                'highlight_description': 'Talk to our team about courses, universities and applications.',
                'sections': [
                    {'id': 'services', 'title': 'Our Services', 'body': 'University selection, application guidance and student support.'},
                    {'id': 'about', 'title': 'About Us', 'body': f'{name} is here to guide you through your education journey.'},
                ],
            })
            # Free can be activated immediately. Paid plans remain pending until a
            # verified payment-provider callback activates them.
            subscription_status = 'active' if selected_plan.monthly_price == 0 else 'pending_payment'
            subscription = Subscription.objects.create(
                consultancy=tenant, plan=selected_plan, status=subscription_status,
            )
            SubscriptionEvent.objects.create(
                subscription=subscription,
                event_type='plan_selected',
                source='signup',
                metadata={
                    'plan_key': selected_plan.key,
                    'currency': selected_plan.currency,
                    'monthly_price': str(selected_plan.monthly_price),
                },
            )
            ConsultancyWebsite.objects.create(
                consultancy=tenant, is_published=False,
                content={
                    'template': 'education-consultancy',
                    'hero_title': f'Your future starts with {name}',
                    'hero_description': 'Personal guidance for your international education journey.',
                    'highlight_title': 'Plan your next step with confidence',
                    'highlight_description': 'Talk to our team about courses, universities and applications.',
                    'sections': [
                        {'id': 'services', 'title': 'Our Services', 'body': 'University selection, application guidance and student support.'},
                        {'id': 'about', 'title': 'About Us', 'body': f'{name} is here to guide you through your education journey.'},
                    ],
                },
            )
    except IntegrityError:
        return Response({'error': 'This email, username or workspace is already registered.'}, status=409)

    return Response({
        'message': 'Your workspace is ready. Sign in to customise your website.',
        'request_status': 'created',
        'consultancy': {'id': tenant.pk, 'name': tenant.name, 'slug': tenant.slug},
        'login_url': '/login',
        'website_draft_created': True,
        'email_verification_required': False,
        'website_draft_created': True,
        'selected_plan': {'key': selected_plan.key, 'name': selected_plan.name,
                          'currency': selected_plan.currency, 'monthly_price': str(selected_plan.monthly_price)},
        'subscription_status': subscription.status,
        'payment_required': subscription.status == 'pending_payment',
        'selected_plan': {
            'key': selected_plan.key,
            'name': selected_plan.name,
            'currency': selected_plan.currency,
            'monthly_price': str(selected_plan.monthly_price),
        },
        'subscription_status': subscription.status,
        'payment_required': subscription.status == 'pending_payment',
    }, status=201)
