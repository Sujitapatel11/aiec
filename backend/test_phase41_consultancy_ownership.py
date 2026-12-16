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

from api.models import (Consultancy, ConsultancyMembership, Lead, StudentProfile, Application, StudentDocument, CounsellingNote, FollowUp, Task, Appointment, StudentDataRetentionRequest, StudentDataLegalHold)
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
        self.assertEqual(deletion.status_code, 404)  # Cross-tenant objects are concealed.
        self.assertTrue(StudentDocument.objects.filter(pk=document.pk).exists())

    def test_student_document_upload_requires_file_before_processing(self):
        # StudentProfile.user is a OneToOneField, so duplicate profiles for one
        # user cannot exist in the database. Validate the reachable request path
        # instead of constructing an impossible ambiguous-profile fixture.
        self.client.force_authenticate(user=self.student_user_a)
        upload = self.client.post(
            '/api/documents/upload/',
            {},
            format='multipart',
        )
        self.assertEqual(upload.status_code, 400)
        self.assertIn('No document file', upload.data['error'])


    def test_related_record_writes_reject_cross_tenant_references(self):
        lead_a = Lead.objects.create(
            consultancy=self.a, name='Tenant A Lead', email='lead-a@example.test', phone='111'
        )
        lead_b = Lead.objects.create(
            consultancy=self.b, name='Tenant B Lead', email='lead-b@example.test', phone='222'
        )
        self.client.force_authenticate(user=self.staff_a)

        cases = [
            ('/api/counselling-notes/', {'lead': lead_b.pk, 'content': 'Cross-tenant note'}),
            ('/api/counselling-notes/', {'student': self.student_b.pk, 'content': 'Cross-tenant note'}),
            ('/api/follow-ups/', {'lead': lead_b.pk, 'title': 'Cross-tenant follow-up', 'due_at': '2030-01-01T10:00:00Z'}),
            ('/api/tasks/', {'student': self.student_b.pk, 'title': 'Cross-tenant task'}),
            ('/api/appointments/', {'lead': lead_b.pk, 'title': 'Cross-tenant appointment', 'appointment_date': '2030-01-01T10:00:00Z'}),
            ('/api/follow-ups/', {'lead': lead_a.pk, 'assigned_to': self.staff_b.pk, 'title': 'Foreign assignee', 'due_at': '2030-01-01T10:00:00Z'}),
        ]
        for url, payload in cases:
            with self.subTest(url=url, payload=payload):
                response = self.client.post(url, payload, format='json')
                self.assertEqual(response.status_code, 400, response.data)

    def test_public_capture_lead_routes_to_requested_active_consultancy(self):
        payload = {'name': 'Tenant B Public Lead', 'email': 'shared@example.test', 'phone': '222'}
        response = self.client.post(
            '/api/capture-lead/', payload, format='json',
            HTTP_X_CONSULTANCY_SLUG='tenant-b',
        )
        self.assertEqual(response.status_code, 201, response.data)
        lead = Lead.objects.get(email='shared@example.test')
        self.assertEqual(lead.consultancy_id, self.b.pk)

    def test_public_capture_rejects_unknown_consultancy(self):
        response = self.client.post(
            '/api/capture-lead/',
            {'name': 'Unknown', 'email': 'unknown@example.test', 'phone': '333'},
            format='json', HTTP_X_CONSULTANCY_SLUG='not-a-tenant',
        )
        self.assertEqual(response.status_code, 404)


    def test_public_questionnaire_and_contact_route_to_requested_consultancy(self):
        contact = self.client.post(
            '/api/contact/',
            {'name': 'Tenant B Contact', 'email': 'contact-b@example.test', 'phone': '444'},
            format='json', HTTP_X_CONSULTANCY_SLUG='tenant-b',
        )
        self.assertEqual(contact.status_code, 201, contact.data)
        self.assertEqual(Lead.objects.get(email='contact-b@example.test').consultancy_id, self.b.pk)

        from unittest.mock import patch
        with patch('api.views.get_ai_recommendations', return_value={'countries': [], 'courses': []}):
            response = self.client.post(
                '/api/questionnaire/',
                {'name': 'Tenant B Questionnaire', 'email': 'questionnaire-b@example.test',
                 'phone': '555', 'city': 'Birgunj', 'education_level': 'Bachelor',
                 'field_of_interest': 'Engineering', 'preferred_countries': ['Canada'],
                 'budget_range': '$20,000', 'english_proficiency': 'IELTS 6.5',
                 'work_experience_years': 0, 'target_intake': 'Within 1 year'},
                format='json', HTTP_X_CONSULTANCY_SLUG='tenant-b',
            )
        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(Lead.objects.get(email='questionnaire-b@example.test').consultancy_id, self.b.pk)


    def test_admin_student_delete_is_blocked_until_retention_workflow_exists(self):
        self.client.force_authenticate(user=self.staff_a)
        response = self.client.delete(f'/api/students/{self.student_a.pk}/')
        self.assertEqual(response.status_code, 409, response.data)
        self.assertTrue(StudentProfile.objects.filter(pk=self.student_a.pk).exists())
        self.assertTrue(User.objects.filter(pk=self.student_user_a.pk).exists())


    def test_student_retention_request_requires_review_and_never_deletes_data(self):
        self.client.force_authenticate(user=self.student_user_a)
        response = self.client.post(
            f'/api/students/{self.student_a.pk}/retention-requests/',
            {'reason': 'I request a review of my stored personal information.'},
            format='json',
        )
        self.assertEqual(response.status_code, 201, response.data)
        request_id = response.data['id']
        self.assertTrue(StudentProfile.objects.filter(pk=self.student_a.pk).exists())
        self.assertEqual(StudentDataRetentionRequest.objects.get(pk=request_id).status, 'pending')

        # Students cannot review requests, and their request remains pending.
        review = self.client.post(
            f'/api/security/retention-requests/{request_id}/review/',
            {'decision': 'approved', 'review_note': 'Reviewed and approved.'},
            format='json',
        )
        self.assertEqual(review.status_code, 403)
        self.assertEqual(StudentDataRetentionRequest.objects.get(pk=request_id).status, 'pending')

    def test_retention_requests_are_tenant_scoped_and_reviewed_by_another_admin(self):
        # Tenant admin submits this request on the student's behalf. The same
        # admin must not approve their own request (maker-checker separation).
        self.client.force_authenticate(user=self.staff_b)
        response = self.client.post(
            f'/api/students/{self.student_b.pk}/retention-requests/',
            {'reason': 'Please review my personal data retention request.'},
            format='json',
        )
        self.assertEqual(response.status_code, 201, response.data)
        request_id = response.data['id']

        self.client.force_authenticate(user=self.staff_a)
        cross_tenant = self.client.post(
            f'/api/security/retention-requests/{request_id}/review/',
            {'decision': 'approved', 'review_note': 'Cross tenant attempt.'},
            format='json',
        )
        self.assertEqual(cross_tenant.status_code, 404)

        self.client.force_authenticate(user=self.staff_b)
        own_request = self.client.post(
            f'/api/security/retention-requests/{request_id}/review/',
            {'decision': 'approved', 'review_note': 'Cannot approve own request.'},
            format='json',
        )
        self.assertEqual(own_request.status_code, 403)
        # The student requested it; a different tenant admin can review it.
        reviewer = User.objects.create_user(username='tenant_b_reviewer', password='ReviewPass123!')
        ConsultancyMembership.objects.create(consultancy=self.b, user=reviewer, role='admin')
        self.client.force_authenticate(user=reviewer)
        approved = self.client.post(
            f'/api/security/retention-requests/{request_id}/review/',
            {'decision': 'approved', 'review_note': 'Approved for controlled manual processing.'},
            format='json',
        )
        self.assertEqual(approved.status_code, 200, approved.data)
        self.assertEqual(StudentDataRetentionRequest.objects.get(pk=request_id).status, 'approved')
        self.assertTrue(StudentProfile.objects.filter(pk=self.student_b.pk).exists())

    def test_only_one_pending_retention_request_per_student(self):
        self.client.force_authenticate(user=self.student_user_a)
        url = f'/api/students/{self.student_a.pk}/retention-requests/'
        payload = {'reason': 'Please review my stored personal data.'}
        self.assertEqual(self.client.post(url, payload, format='json').status_code, 201)
        self.assertEqual(self.client.post(url, payload, format='json').status_code, 409)



    def test_retention_preflight_is_read_only_tenant_scoped_and_reports_storage_dependencies(self):
        StudentDocument.objects.create(
            student=self.student_b, document_type='Passport',
            file_url='https://example.test/passport.pdf',
            public_id='legacy/passport',
            storage_type='legacy_public',
        )
        self.client.force_authenticate(user=self.staff_a)
        cross_tenant = self.client.get(
            f'/api/students/{self.student_b.pk}/retention-preflight/'
        )
        self.assertEqual(cross_tenant.status_code, 404)

        self.client.force_authenticate(user=self.staff_b)
        before_apps = Application.objects.filter(student=self.student_b).count()
        before_docs = StudentDocument.objects.filter(student=self.student_b).count()
        result = self.client.get(
            f'/api/students/{self.student_b.pk}/retention-preflight/'
        )
        self.assertEqual(result.status_code, 200, result.data)
        self.assertEqual(result.data['dependencies']['applications'], before_apps)
        self.assertEqual(result.data['dependencies']['student_documents'], before_docs)
        self.assertEqual(result.data['document_storage']['legacy_public'], 1)
        self.assertEqual(result.data['document_storage']['with_provider_public_id'], 1)
        self.assertFalse(result.data['processing_allowed'])
        self.assertTrue(StudentProfile.objects.filter(pk=self.student_b.pk).exists())
        self.assertEqual(Application.objects.filter(student=self.student_b).count(), before_apps)
        self.assertEqual(StudentDocument.objects.filter(student=self.student_b).count(), before_docs)

    def test_legal_hold_blocks_retention_approval_until_admin_releases_it(self):
        # Student B submits; a different admin reviews after a hold is placed.
        self.client.force_authenticate(user=self.student_user_b)
        request = self.client.post(
            f'/api/students/{self.student_b.pk}/retention-requests/',
            {'reason': 'Please review my personal data retention request.'},
            format='json',
        )
        self.assertEqual(request.status_code, 201, request.data)
        request_id = request.data['id']

        self.client.force_authenticate(user=self.staff_b)
        placed = self.client.post(
            f'/api/students/{self.student_b.pk}/legal-holds/',
            {'reason': 'Preserve records while a legal matter is pending.'},
            format='json',
        )
        self.assertEqual(placed.status_code, 201, placed.data)
        hold_id = placed.data['id']

        reviewer = User.objects.create_user(username='tenant_b_hold_reviewer', password='ReviewPass123!')
        ConsultancyMembership.objects.create(consultancy=self.b, user=reviewer, role='admin')
        self.client.force_authenticate(user=reviewer)
        blocked = self.client.post(
            f'/api/security/retention-requests/{request_id}/review/',
            {'decision': 'approved', 'review_note': 'Reviewed and approved.'},
            format='json',
        )
        self.assertEqual(blocked.status_code, 409)
        self.assertEqual(StudentDataRetentionRequest.objects.get(pk=request_id).status, 'pending')

        released = self.client.post(
            f'/api/security/legal-holds/{hold_id}/release/',
            {'release_reason': 'Legal review confirms preservation is no longer required.'},
            format='json',
        )
        self.assertEqual(released.status_code, 200, released.data)
        self.assertFalse(StudentDataLegalHold.objects.get(pk=hold_id).active)

        approved = self.client.post(
            f'/api/security/retention-requests/{request_id}/review/',
            {'decision': 'approved', 'review_note': 'Approved for controlled processing.'},
            format='json',
        )
        self.assertEqual(approved.status_code, 200, approved.data)
        self.assertTrue(StudentProfile.objects.filter(pk=self.student_b.pk).exists())

    def test_legal_holds_are_tenant_scoped_and_staff_cannot_place_or_release(self):
        self.client.force_authenticate(user=self.staff_a)
        cross_tenant = self.client.post(
            f'/api/students/{self.student_b.pk}/legal-holds/',
            {'reason': 'Preserve records while a legal matter is pending.'},
            format='json',
        )
        self.assertEqual(cross_tenant.status_code, 404)

        staff = User.objects.create_user(username='tenant_b_staff_member', password='StaffPass123!')
        ConsultancyMembership.objects.create(consultancy=self.b, user=staff, role='staff')
        self.client.force_authenticate(user=staff)
        forbidden = self.client.post(
            f'/api/students/{self.student_b.pk}/legal-holds/',
            {'reason': 'Preserve records while a legal matter is pending.'},
            format='json',
        )
        self.assertEqual(forbidden.status_code, 403)

        self.client.force_authenticate(user=self.staff_b)
        created = self.client.post(
            f'/api/students/{self.student_b.pk}/legal-holds/',
            {'reason': 'Preserve records while a legal matter is pending.'},
            format='json',
        )
        self.assertEqual(created.status_code, 201, created.data)
        hold_id = created.data['id']

        self.client.force_authenticate(user=self.staff_a)
        foreign_release = self.client.post(
            f'/api/security/legal-holds/{hold_id}/release/',
            {'release_reason': 'This tenant has no authority to release this hold.'},
            format='json',
        )
        self.assertEqual(foreign_release.status_code, 404)
        self.assertTrue(StudentDataLegalHold.objects.get(pk=hold_id).active)

    def test_only_one_active_legal_hold_per_student(self):
        self.client.force_authenticate(user=self.staff_a)
        url = f'/api/students/{self.student_a.pk}/legal-holds/'
        payload = {'reason': 'Preserve records while a legal matter is pending.'}
        self.assertEqual(self.client.post(url, payload, format='json').status_code, 201)
        self.assertEqual(self.client.post(url, payload, format='json').status_code, 409)

    def test_student_can_only_list_own_applications(self):
        self.client.force_authenticate(user=self.student_user_a)
        response = self.client.get(f'/api/students/{self.student_b.pk}/applications/')
        self.assertEqual(response.status_code, 404)
