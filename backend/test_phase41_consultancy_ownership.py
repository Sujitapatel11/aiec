import os
from datetime import timedelta

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aiec.settings')

import django
django.setup()

from django.contrib.auth.models import User
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient
from rest_framework.authtoken.models import Token

from api.models import Consultancy, ConsultancyMembership, Lead, StudentProfile, Application, StudentDocument
from api.tenancy import get_active_consultancy_for_user, get_active_membership_for_user


class ConsultancyOwnershipTests(TestCase):
    def setUp(self):
        self.a = Consultancy.objects.create(name='Tenant A', slug='tenant-a')
        self.b = Consultancy.objects.create(name='Tenant B', slug='tenant-b')
        self.staff_a = User.objects.create_user(
            username='tenant_a_staff', password='StaffPass123!', is_staff=True
        )
        self.staff_b = User.objects.create_user(
            username='tenant_b_staff', password='StaffPass123!', is_staff=True
        )
        ConsultancyMembership.objects.create(
            consultancy=self.a, user=self.staff_a, role='admin'
        )
        ConsultancyMembership.objects.create(
            consultancy=self.b, user=self.staff_b, role='admin'
        )
        self.student_user_a = User.objects.create_user(
            username='tenant_a_student', password='StudentPass123!'
        )
        self.student_user_b = User.objects.create_user(
            username='tenant_b_student', password='StudentPass123!'
        )
        self.student_a = StudentProfile.objects.create(
            user=self.student_user_a, full_name='Tenant A Student',
            phone='111', destination_country='Canada', consultancy=self.a,
            enrolled_by=self.staff_a,
        )
        self.student_b = StudentProfile.objects.create(
            user=self.student_user_b, full_name='Tenant B Student',
            phone='222', destination_country='Canada', consultancy=self.b,
            enrolled_by=self.staff_b,
        )
        self.app_b = Application.objects.create(
            student=self.student_b, university_name='Tenant B University',
            course_name='Engineering', intake='Fall 2030',
        )
        self.client = APIClient()

    def test_membership_resolver_requires_active_membership(self):
        self.assertEqual(get_active_consultancy_for_user(self.staff_a), self.a)
        self.assertIsNone(get_active_consultancy_for_user(self.student_user_a))

    def test_membership_resolver_requires_explicit_selection_for_multiple_tenants(self):
        ConsultancyMembership.objects.create(
            consultancy=self.b, user=self.staff_a, role='staff'
        )
        self.assertIsNone(get_active_consultancy_for_user(self.staff_a))
        self.assertEqual(
            get_active_consultancy_for_user(self.staff_a, str(self.a.pk)), self.a
        )
        self.assertIsNone(
            get_active_consultancy_for_user(self.staff_a, 'not-an-id')
        )


    def test_membership_resolver_rejects_anonymous_user(self):
        from django.contrib.auth.models import AnonymousUser

        self.assertIsNone(get_active_membership_for_user(AnonymousUser()))

    def test_direct_membership_resolver_requires_explicit_selection_for_multiple_tenants(self):
        ConsultancyMembership.objects.create(
            consultancy=self.b, user=self.staff_a, role='staff'
        )
        self.assertIsNone(get_active_membership_for_user(self.staff_a))
        selected = get_active_membership_for_user(self.staff_a, str(self.a.pk))
        self.assertIsNotNone(selected)
        self.assertEqual(selected.consultancy, self.a)
        self.assertIsNone(get_active_membership_for_user(self.staff_a, 'not-an-id'))

    def test_membership_resolver_returns_authoritative_tenant_role(self):
        membership = get_active_membership_for_user(self.staff_a)
        self.assertIsNotNone(membership)
        self.assertEqual(membership.consultancy, self.a)
        self.assertEqual(membership.role, 'admin')

    def test_inactive_membership_is_not_resolved(self):
        ConsultancyMembership.objects.filter(
            consultancy=self.a, user=self.staff_a
        ).update(is_active=False)
        self.assertIsNone(get_active_membership_for_user(self.staff_a))
        self.assertIsNone(get_active_consultancy_for_user(self.staff_a))

    def test_inactive_tenant_membership_is_not_resolved(self):
        self.a.is_active = False
        self.a.save(update_fields=['is_active'])
        self.assertIsNone(get_active_membership_for_user(self.staff_a))

    def test_platform_superuser_without_membership_has_no_tenant_access(self):
        platform_admin = User.objects.create_superuser(
            username='platform_admin', email='platform@example.test',
            password='PlatformPass123!'
        )
        self.assertIsNone(get_active_membership_for_user(platform_admin))
        self.assertIsNone(get_active_consultancy_for_user(platform_admin))

    def test_staff_cannot_list_or_retrieve_another_tenant_student(self):
        self.client.force_authenticate(user=self.staff_a)
        listing = self.client.get('/api/students/')
        self.assertEqual(listing.status_code, 200)
        returned_ids = [row['id'] for row in listing.data['results']]
        self.assertIn(self.student_a.pk, returned_ids)
        self.assertNotIn(self.student_b.pk, returned_ids)

        detail = self.client.get(f'/api/students/{self.student_b.pk}/')
        self.assertEqual(detail.status_code, 404)

    def test_staff_cannot_access_another_tenant_application(self):
        self.client.force_authenticate(user=self.staff_a)
        response = self.client.get(f'/api/applications/{self.app_b.pk}/')
        self.assertEqual(response.status_code, 403)

    def test_login_rotates_existing_token_and_old_token_is_rejected(self):
        old_token = Token.objects.create(user=self.staff_a)

        response = self.client.post(
            '/api/auth/login/',
            {'username': self.staff_a.username, 'password': 'StaffPass123!', 'role': 'admin'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(response.data['token'], old_token.key)
        self.assertFalse(Token.objects.filter(key=old_token.key).exists())

        old_client = APIClient()
        old_client.credentials(HTTP_AUTHORIZATION=f'Token {old_token.key}')
        self.assertEqual(old_client.get('/api/leads/').status_code, 401)

        new_client = APIClient()
        new_client.credentials(HTTP_AUTHORIZATION=f"Token {response.data['token']}")
        self.assertEqual(new_client.get('/api/leads/').status_code, 200)

    @override_settings(AUTH_TOKEN_TTL_SECONDS=60)
    def test_expired_token_is_rejected_by_api_authentication(self):
        token = Token.objects.create(user=self.staff_a)
        Token.objects.filter(pk=token.pk).update(created=timezone.now() - timedelta(seconds=61))

        self.client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        response = self.client.get('/api/leads/')

        self.assertEqual(response.status_code, 401)
        self.assertFalse(Token.objects.filter(pk=token.pk).exists())

    def test_staff_cannot_read_or_modify_documents_from_another_tenant(self):
        document = StudentDocument.objects.create(
            student=self.student_b,
            document_type='Passport',
            file_url='https://example.test/private/passport.pdf',
            public_id='tenant-b/passport',
            file_name='passport.pdf',
            uploaded_by=self.staff_b,
        )
        self.client.force_authenticate(user=self.staff_a)

        listing = self.client.get(
            '/api/documents/',
            {'student_id': self.student_b.pk},
        )
        self.assertEqual(listing.status_code, 404)

        verification = self.client.patch(
            f'/api/documents/{document.pk}/status/',
            {'verification_status': 'verified'},
            format='json',
        )
        self.assertEqual(verification.status_code, 404)

        deletion = self.client.delete(f'/api/documents/{document.pk}/')
        self.assertEqual(deletion.status_code, 403)
        self.assertTrue(StudentDocument.objects.filter(pk=document.pk).exists())

    def test_student_document_endpoints_reject_ambiguous_profiles(self):
        StudentProfile.objects.create(
            user=self.student_user_a,
            full_name='Second Tenant A Student Profile',
            phone='333',
            destination_country='Canada',
            consultancy=self.b,
            enrolled_by=self.staff_b,
        )
        self.client.force_authenticate(user=self.student_user_a)

        listing = self.client.get('/api/documents/')
        self.assertEqual(listing.status_code, 409)

        upload = self.client.post(
            '/api/documents/upload/',
            {},
            format='multipart',
        )
        # Missing file is validated before identity resolution; no data is exposed.
        self.assertEqual(upload.status_code, 400)

    def test_student_can_only_list_own_applications(self):
        self.client.force_authenticate(user=self.student_user_a)
        response = self.client.get(f'/api/students/{self.student_b.pk}/applications/')
        self.assertEqual(response.status_code, 404)
