from datetime import timedelta
from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from api.models import Consultancy, ConsultancyMembership, Plan, PlanEntitlement, Subscription
from api.subscriptions import get_effective_plan, has_entitlement, get_entitlement_value


class SubscriptionEntitlementTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.free = Plan.objects.create(key='free', name='Free', currency='NPR', monthly_price=0)
        PlanEntitlement.objects.create(plan=cls.free, key='crm.leads', value=False)
        PlanEntitlement.objects.create(plan=cls.free, key='staff.seats', value=1)
        cls.starter = Plan.objects.create(key='starter', name='Starter', currency='NPR', monthly_price=500)
        PlanEntitlement.objects.create(plan=cls.starter, key='crm.leads', value=True)
        PlanEntitlement.objects.create(plan=cls.starter, key='staff.seats', value=3)
        cls.tenant = Consultancy.objects.create(name='Test Consultancy', slug='test-consultancy')
        cls.user = User.objects.create_user(username='owner', password='test-password')
        ConsultancyMembership.objects.create(consultancy=cls.tenant, user=cls.user, role='owner')

    def test_missing_subscription_defaults_to_free(self):
        self.assertEqual(get_effective_plan(self.tenant), self.free)
        self.assertFalse(has_entitlement(self.tenant, 'crm.leads'))
        self.assertEqual(get_entitlement_value(self.tenant, 'staff.seats'), 1)

    def test_active_subscription_grants_entitlements(self):
        Subscription.objects.create(consultancy=self.tenant, plan=self.starter, status='active')
        self.assertEqual(get_effective_plan(self.tenant), self.starter)
        self.assertTrue(has_entitlement(self.tenant, 'crm.leads'))

    def test_expired_subscription_falls_back_to_free(self):
        Subscription.objects.create(consultancy=self.tenant, plan=self.starter, status='active',
                                    current_period_end=timezone.now() - timedelta(seconds=1))
        self.assertEqual(get_effective_plan(self.tenant), self.free)

    def test_ambiguous_memberships_require_tenant_selection(self):
        other = Consultancy.objects.create(name='Other', slug='other')
        ConsultancyMembership.objects.create(consultancy=other, user=self.user, role='owner')
        client = APIClient()
        client.force_authenticate(self.user)
        self.assertEqual(client.get('/api/subscription/current/').status_code, 403)

    def test_current_subscription_is_scoped_to_active_membership(self):
        Subscription.objects.create(consultancy=self.tenant, plan=self.starter, status='active')
        client = APIClient()
        client.force_authenticate(self.user)
        response = client.get('/api/subscription/current/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['plan']['key'], 'starter')

    def test_free_plan_blocks_lead_api(self):
        client = APIClient()
        client.force_authenticate(self.user)
        response = client.get('/api/leads/')
        self.assertEqual(response.status_code, 403)
        self.assertIn('plan_upgrade_required', str(response.data))

    def test_starter_plan_allows_lead_api(self):
        Subscription.objects.create(consultancy=self.tenant, plan=self.starter, status='active')
        client = APIClient()
        client.force_authenticate(self.user)
        response = client.get('/api/leads/')
        self.assertNotEqual(response.status_code, 403)

    def test_staff_seat_limit_blocks_creation(self):
        # One owner plus one staff account fills the Free plan's single staff seat.
        staff_user = User.objects.create_user(username='existing-staff', password='test-password')
        ConsultancyMembership.objects.create(consultancy=self.tenant, user=staff_user, role='staff')
        client = APIClient()
        client.force_authenticate(self.user)
        response = client.post('/api/auth/users/', {
            'username': 'new-staff', 'password': 'StrongerPass123',
            'first_name': 'New', 'last_name': 'Staff', 'role': 'staff',
        }, format='json')
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.data['code'], 'plan_limit_reached')
