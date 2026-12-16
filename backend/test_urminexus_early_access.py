from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from api.models import UrmiNexusEarlyAccessRequest


class UrmiNexusEarlyAccessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        cache.clear()
        self.url = '/api/public/urminexus/early-access/'
        self.valid_payload = {
            'name': 'Alex Example',
            'consultancy': 'Example Education',
            'email': 'alex@example.com',
            'role': 'Owner / Founder',
            'country': 'Nepal',
            'message': 'We need a clearer application workflow.',
            'consent': True,
            'website': '',
        }

    def test_valid_submission_creates_minimal_business_interest(self):
        response = self.client.post(self.url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, 201)
        self.assertEqual(UrmiNexusEarlyAccessRequest.objects.count(), 1)
        saved = UrmiNexusEarlyAccessRequest.objects.get()
        self.assertEqual(saved.email, 'alex@example.com')
        self.assertIsNotNone(saved.consented_at)

    def test_duplicate_email_returns_generic_success_without_duplicate_row(self):
        self.client.post(self.url, self.valid_payload, format='json')
        response = self.client.post(self.url, self.valid_payload, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(UrmiNexusEarlyAccessRequest.objects.count(), 1)

    def test_consent_is_required(self):
        payload = {**self.valid_payload, 'consent': False}
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(UrmiNexusEarlyAccessRequest.objects.count(), 0)

    def test_invalid_email_is_rejected(self):
        payload = {**self.valid_payload, 'email': 'not-an-email'}
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(UrmiNexusEarlyAccessRequest.objects.count(), 0)

    def test_honeypot_submission_is_ignored(self):
        payload = {**self.valid_payload, 'website': 'https://spam.example'}
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(UrmiNexusEarlyAccessRequest.objects.count(), 0)

    def test_oversized_message_is_rejected(self):
        payload = {**self.valid_payload, 'message': 'x' * 1001}
        response = self.client.post(self.url, payload, format='json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(UrmiNexusEarlyAccessRequest.objects.count(), 0)
