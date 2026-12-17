from django.utils import timezone
from .models import Plan, Subscription

ACTIVE_STATUSES = ('trialing', 'active', 'past_due', 'grandfathered')

def get_effective_subscription(consultancy):
    if consultancy is None:
        return None
    subscription = Subscription.objects.select_related('plan').filter(
        consultancy=consultancy, status__in=ACTIVE_STATUSES
    ).order_by('-created_at', '-id').first()
    if subscription is None:
        return None
    now = timezone.now()
    if subscription.status != 'grandfathered' and subscription.current_period_end and subscription.current_period_end <= now:
        return None
    if subscription.status == 'past_due' and (not subscription.grace_period_end or subscription.grace_period_end <= now):
        return None
    return subscription

def get_effective_plan(consultancy):
    subscription = get_effective_subscription(consultancy)
    if subscription and subscription.plan.is_active:
        return subscription.plan
    return Plan.objects.filter(key='free', is_active=True).first()

def entitlement_map(plan):
    return {item.key: item.value for item in plan.entitlements.all()} if plan else {}

def has_entitlement(consultancy, key):
    value = entitlement_map(get_effective_plan(consultancy)).get(key, False)
    return value is True or (isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0)

def get_entitlement_value(consultancy, key, default=None):
    return entitlement_map(get_effective_plan(consultancy)).get(key, default)
