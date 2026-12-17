from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from .models import Consultancy, ConsultancyMembership

User = get_user_model()


class ConsultancyWorkspaceSignupTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.payload = {
            "consultancy_name": "Test Global Education",
            "owner_name": "Test Owner",
            "email": "owner@example.test",
            "username": "test-owner",
            "password": "ValidStrongPass!123",
            "consent": True,
        }

    def test_signup_creates_tenant_owner_and_membership(self):
        response = self.client.post(
            "/api/public/consultancy-signup/", self.payload, format="json"
        )
        self.assertEqual(response.status_code, 201, response.data)
        tenant = Consultancy.objects.get(slug="test-global-education")
        owner = User.objects.get(username="test-owner")
        membership = ConsultancyMembership.objects.get(
            consultancy=tenant, user=owner
        )
        self.assertEqual(membership.role, "owner")
        self.assertTrue(membership.is_active)
        self.assertTrue(tenant.is_active)
        self.assertTrue(owner.check_password(self.payload["password"]))
        self.assertEqual(response.data["consultancy"]["id"], tenant.pk)

    def test_signup_rejects_missing_consent(self):
        payload = {**self.payload, "consent": False}
        response = self.client.post(
            "/api/public/consultancy-signup/", payload, format="json"
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Consultancy.objects.filter(name=payload["consultancy_name"]).exists())

    def test_signup_rejects_duplicate_email(self):
        User.objects.create_user(
            username="existing", email=self.payload["email"], password="ValidStrongPass!123"
        )
        response = self.client.post(
            "/api/public/consultancy-signup/", self.payload, format="json"
        )
        self.assertEqual(response.status_code, 409)

    def test_signup_rejects_duplicate_username(self):
        User.objects.create_user(
            username=self.payload["username"], email="other@example.test",
            password="ValidStrongPass!123"
        )
        response = self.client.post(
            "/api/public/consultancy-signup/", self.payload, format="json"
        )
        self.assertEqual(response.status_code, 409)
