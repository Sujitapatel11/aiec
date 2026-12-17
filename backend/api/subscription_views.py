from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .tenancy import get_active_membership_for_user
from .models import Plan
from .subscriptions import get_effective_subscription, get_effective_plan, entitlement_map


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_subscription(request):
    membership = get_active_membership_for_user(
        request.user, request.headers.get('X-Consultancy-ID')
    )
    if not membership or membership.role not in ('owner', 'admin', 'staff'):
        return Response({'error': 'An active consultancy membership is required.'}, status=403)
    tenant = membership.consultancy
    subscription = get_effective_subscription(tenant)
    plan = get_effective_plan(tenant)
    if plan is None:
        return Response({'error': 'Plan catalogue is not configured.'}, status=503)
    return Response({
        'consultancy_id': tenant.pk,
        'plan': {'key': plan.key, 'name': plan.name, 'currency': plan.currency,
                 'monthly_price': str(plan.monthly_price), 'version': plan.version},
        'subscription': ({
            'status': subscription.status,
            'current_period_start': subscription.current_period_start,
            'current_period_end': subscription.current_period_end,
            'grace_period_end': subscription.grace_period_end,
        } if subscription else {'status': 'free_default'}),
        'entitlements': entitlement_map(plan),
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def plan_catalog(request):
    plans = Plan.objects.filter(is_active=True).prefetch_related('entitlements')
    return Response([{
        'key': plan.key, 'name': plan.name, 'currency': plan.currency,
        'monthly_price': str(plan.monthly_price), 'version': plan.version,
        'entitlements': entitlement_map(plan),
    } for plan in plans])
