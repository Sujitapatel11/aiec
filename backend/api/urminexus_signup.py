"""Public UrmiNexus workspace signup.

This endpoint intentionally uses the existing Consultancy and ConsultancyMembership
models only. It does not depend on website-builder models or the unfinished
subscription schema, so it can be safely deployed to the current AIEC backend.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils.text import slugify
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.throttling import AnonRateThrottle

from .models import Consultancy, ConsultancyMembership, ConsultancyWebsite, Plan, Subscription, SubscriptionEvent

User = get_user_model()


class ConsultancySignupThrottle(AnonRateThrottle):
    scope = "consultancy_signup"


@api_view(["POST"])
@permission_classes([AllowAny])
@throttle_classes([ConsultancySignupThrottle])
def request_consultancy_workspace(request):
    """Create an active consultancy and its first owner atomically."""
    name = str(request.data.get("consultancy_name") or "").strip()
    owner_name = str(request.data.get("owner_name") or "").strip()
    email = str(request.data.get("email") or "").strip().lower()
    username = str(request.data.get("username") or "").strip()
    password = request.data.get("password") or ""
    consent = request.data.get("consent") is True
    plan_key = str(request.data.get('plan_key') or 'free').strip().lower()
    selected_plan = Plan.objects.filter(key=plan_key, is_active=True).first()
    if selected_plan is None:
        return Response({'error': 'Selected plan is not available. Please choose a listed plan.'}, status=status.HTTP_400_BAD_REQUEST)

    if not all((name, owner_name, email, username, password)) or not consent:
        return Response(
            {"error": "All fields and consent are required."},
            status=status.HTTP_400_BAD_REQUEST,
        )
    if len(name) > 200 or len(owner_name) > 150 or len(username) > 150:
        return Response(
            {"error": "One or more fields exceed the allowed length."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    from django.core.validators import validate_email
    try:
        validate_email(email)
        validate_password(password)
    except ValidationError as exc:
        return Response({"error": exc.messages}, status=status.HTTP_400_BAD_REQUEST)

    if User.objects.filter(email__iexact=email).exists():
        return Response(
            {"error": "This email is already registered."},
            status=status.HTTP_409_CONFLICT,
        )
    if User.objects.filter(username__iexact=username).exists():
        return Response(
            {"error": "This username is already registered."},
            status=status.HTTP_409_CONFLICT,
        )

    base_slug = slugify(name)[:70].strip("-")
    if not base_slug:
        return Response(
            {"error": "Choose a consultancy name containing letters or numbers."},
            status=status.HTTP_400_BAD_REQUEST,
        )

    try:
        with transaction.atomic():
            slug = base_slug
            suffix = 2
            while Consultancy.objects.filter(slug=slug).exists():
                slug = f"{base_slug[:76]}-{suffix}"
                suffix += 1
                if suffix > 1000:
                    return Response(
                        {"error": "Unable to reserve a workspace name. Try again."},
                        status=status.HTTP_503_SERVICE_UNAVAILABLE,
                    )

            tenant = Consultancy.objects.create(
                name=name,
                slug=slug,
                is_active=True,
            )
            owner = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=owner_name[:150],
                is_active=True,
            )
            ConsultancyMembership.objects.create(
                consultancy=tenant,
                user=owner,
                role="owner",
                is_active=True,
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
    except IntegrityError:
        return Response(
            {"error": "This email, username or workspace is already registered."},
            status=status.HTTP_409_CONFLICT,
        )

    return Response(
        {
            "message": "Your workspace is ready. Sign in to start setting it up.",
            "request_status": "created",
            "consultancy": {
                "id": tenant.pk,
                "name": tenant.name,
                "slug": tenant.slug,
            },
            "login_url": "/login",
            "email_verification_required": False,
            "website_draft_created": True,
            "selected_plan": {"key": selected_plan.key, "name": selected_plan.name,
                              "currency": selected_plan.currency, "monthly_price": str(selected_plan.monthly_price)},
            "subscription_status": subscription.status,
            "payment_required": subscription.status == 'pending_payment',
        },
        status=status.HTTP_201_CREATED,
    )
