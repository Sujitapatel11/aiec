from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Consultancy, Plan, Subscription, SubscriptionEvent

User = get_user_model()


class SignupPlanSelectionTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.payload = {
            'consultancy_name': 'Plan Choice Academy',
            'owner_name': 'Test Owner',
            'email': 'plan-owner@example.test',
            'username': 'plan-owner',
            'password': 'StrongPass!9842',
            'consent': True,
        }

    def test_free_plan_is_activated_on_signup(self):
        response = self.client.post(
            '/api/public/consultancy-signup/',
            {**self.payload, 'plan_key': 'free'},
            format='json',
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['selected_plan']['key'], 'free')
        self.assertEqual(response.data['subscription_status'], 'active')
        self.assertFalse(response.data['payment_required'])
        tenant = Consultancy.objects.get(pk=response.data['consultancy']['id'])
        subscription = Subscription.objects.get(consultancy=tenant)
        self.assertEqual(subscription.plan.key, 'free')
        self.assertEqual(subscription.status, 'active')
        self.assertTrue(SubscriptionEvent.objects.filter(
            subscription=subscription, event_type='plan_selected'
        ).exists())

    def test_paid_plan_is_pending_until_payment_confirmation(self):
        response = self.client.post(
            '/api/public/consultancy-signup/',
            {**self.payload, 'plan_key': 'growth'},
            format='json',
        )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(response.data['selected_plan']['key'], 'growth')
        self.assertEqual(response.data['selected_plan']['monthly_price'], '750.00')
        self.assertEqual(response.data['subscription_status'], 'pending_payment')
        self.assertTrue(response.data['payment_required'])
        tenant = Consultancy.objects.get(pk=response.data['consultancy']['id'])
        subscription = Subscription.objects.get(consultancy=tenant)
        self.assertEqual(subscription.status, 'pending_payment')
        # Pending paid intent must not grant paid entitlements.
        from .subscriptions import get_effective_plan
        self.assertEqual(get_effective_plan(tenant).key, 'free')

    def test_unknown_plan_is_rejected_without_creating_workspace(self):
        existing_tenant_ids = set(Consultancy.objects.values_list('id', flat=True))
        response = self.client.post(
            '/api/public/consultancy-signup/',
            {**self.payload, 'plan_key': 'enterprise'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            set(Consultancy.objects.values_list('id', flat=True)),
            existing_tenant_ids,
        )
        self.assertFalse(User.objects.filter(username='plan-owner').exists())
