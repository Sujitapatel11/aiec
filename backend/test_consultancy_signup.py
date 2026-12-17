from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from api.models import Consultancy, ConsultancyMembership, ConsultancyWebsite

User = get_user_model()


class PublicConsultancySignupTests(TestCase):
    def setUp(self):
        cache.clear()
        self.client = APIClient()
        self.url = '/api/public/consultancy-signup/'
        self.payload = {
            'consultancy_name': 'North Star Education',
            'owner_name': 'Taylor Example',
            'email': 'taylor@example.test',
            'username': 'taylor_owner',
            'password': 'VeryStrong-Password-947!',
            'consent': True,
        }

    def test_signup_creates_disabled_isolated_workspace_and_owner(self):
        response = self.client.post(self.url, self.payload, format='json')
        self.assertEqual(response.status_code, 202)
        tenant = Consultancy.objects.get(slug='north-star-education')
        owner = User.objects.get(username='taylor_owner')
        membership = ConsultancyMembership.objects.get(consultancy=tenant, user=owner)
        self.assertFalse(tenant.is_active)
        self.assertFalse(owner.is_active)
        self.assertTrue(owner.check_password(self.payload['password']))
        self.assertFalse(membership.is_active)
        self.assertEqual(membership.role, 'owner')
        self.assertTrue(ConsultancyWebsite.objects.filter(consultancy=tenant, is_published=False).exists())

    def test_signup_does_not_duplicate_existing_identity(self):
        self.client.post(self.url, self.payload, format='json')
        response = self.client.post(self.url, {**self.payload, 'consultancy_name': 'Another Consultancy'}, format='json')
        self.assertEqual(response.status_code, 409)
        self.assertEqual(User.objects.filter(username='taylor_owner').count(), 1)
        self.assertEqual(Consultancy.objects.count(), 1)

    def test_signup_requires_consent_and_all_fields(self):
        response = self.client.post(self.url, {**self.payload, 'consent': False}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Consultancy.objects.count(), 0)

    def test_signup_rejects_invalid_email(self):
        response = self.client.post(self.url, {**self.payload, 'email': 'not-an-email'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Consultancy.objects.count(), 0)

    def test_signup_rejects_weak_password(self):
        response = self.client.post(self.url, {**self.payload, 'password': 'password'}, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(Consultancy.objects.count(), 0)
