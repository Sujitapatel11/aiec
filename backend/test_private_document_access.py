import os
import csv

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "aiec.settings")

import django
django.setup()

from django.contrib.auth.models import User
from django.test import TestCase
from rest_framework.test import APIClient
from unittest.mock import patch

from api.models import (
    Application, ApplicationDocumentRequirement, ApplicationOffer, Consultancy,
    ConsultancyMembership, Country, CountryDocumentRequirement,
    CountryDocumentTemplate, SecurityAuditEvent, StudentDocument, StudentProfile,
)
from api.serializers import (
    ApplicationDocumentRequirementSerializer, ApplicationOfferSerializer,
    StudentDocumentSerializer,
)
from test_tenancy_helpers import attach_test_membership


class PrivateStudentDocumentAccessTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.staff = User.objects.create_user(username="private_doc_staff", password="pass")
        self.admin = User.objects.create_user(username="private_doc_admin", password="pass")
        self.student_user = User.objects.create_user(username="private_doc_student", password="pass")
        self.other_student_user = User.objects.create_user(username="private_doc_other", password="pass")

        self.staff_membership = attach_test_membership(self.staff, role="staff")
        self.admin_membership = attach_test_membership(self.admin, role="admin")
        self.consultancy = self.staff_membership.consultancy

        self.student = StudentProfile.objects.create(
            user=self.student_user,
            full_name="Private Document Student",
            phone="9800000001",
            destination_country="Canada",
            consultancy=self.consultancy,
            enrolled_by=self.staff,
        )
        self.other_student = StudentProfile.objects.create(
            user=self.other_student_user,
            full_name="Other Private Document Student",
            phone="9800000002",
            destination_country="Canada",
            consultancy=self.consultancy,
        )
        self.document = StudentDocument.objects.create(
            student=self.student,
            document_type="Passport",
            file_url="https://storage.example.test/private/passport.pdf",
            public_id="private/passport",
            file_name="passport.pdf",
            uploaded_by=self.student_user,
        )


    def test_student_profile_update_creates_minimal_audit_event(self):
        self.client.force_authenticate(user=self.staff)
        response = self.client.patch(
            f"/api/students/{self.student.pk}/",
            {"phone": "9800000099", "notes": "Updated by test"},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        event = SecurityAuditEvent.objects.get(action="student.profile.update")
        self.assertEqual(event.consultancy_id, self.consultancy.id)
        self.assertEqual(event.actor_id, self.staff.id)
        self.assertEqual(event.target_id, str(self.student.pk))
        self.assertEqual(set(event.metadata["changed_fields"]), {"phone", "notes"})

    def test_staff_student_delete_is_denied_and_audited(self):
        self.client.force_authenticate(user=self.staff)
        response = self.client.delete(f"/api/students/{self.student.pk}/")
        self.assertEqual(response.status_code, 403)
        self.assertTrue(StudentProfile.objects.filter(pk=self.student.pk).exists())
        event = SecurityAuditEvent.objects.get(action="student.record.delete")
        self.assertEqual(event.outcome, "denied")
        self.assertEqual(event.metadata, {"reason_code": "insufficient_role"})

    def test_admin_student_delete_is_blocked_until_retention_processing_exists(self):
        self.client.force_authenticate(user=self.admin)
        student_id = self.student.pk
        user_id = self.student.user_id
        response = self.client.delete(f"/api/students/{student_id}/")
        self.assertEqual(response.status_code, 409)
        self.assertTrue(StudentProfile.objects.filter(pk=student_id).exists())
        self.assertTrue(User.objects.filter(pk=user_id).exists())
        event = SecurityAuditEvent.objects.get(action="student.record.delete")
        self.assertEqual(event.outcome, "denied")
        self.assertEqual(event.target_id, str(student_id))
        self.assertEqual(event.actor_id, self.admin.id)
        self.assertEqual(event.metadata, {"reason_code": "retention_workflow_not_implemented"})


    def test_student_can_export_own_minimized_data_and_export_is_audited(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(f"/api/students/{self.student.pk}/export/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("text/csv", response["Content-Type"])
        self.assertIn("attachment;", response["Content-Disposition"])
        self.assertEqual(response["Cache-Control"], "no-store, private")
        self.assertIn("Private Document Student", response.content.decode())
        self.assertNotIn("notes", response.content.decode().lower())
        self.assertNotIn("storage.example.test", response.content.decode())
        event = SecurityAuditEvent.objects.get(action="student.data.export")
        self.assertEqual(event.outcome, "success")
        self.assertEqual(event.actor_id, self.student_user.id)

    def test_export_neutralizes_spreadsheet_formula_cells(self):
        self.student.full_name = "=HYPERLINK(\"https://attacker.example\",\"click\")"
        self.student.save(update_fields=["full_name"])
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(f"/api/students/{self.student.pk}/export/")
        body = response.content.decode()
        self.assertEqual(response.status_code, 200)
        rows = list(csv.reader(body.splitlines()))
        self.assertEqual(rows[1][2], "'=HYPERLINK(\"https://attacker.example\",\"click\")")

    def test_student_cannot_export_another_students_data(self):
        self.client.force_authenticate(user=self.other_student_user)
        response = self.client.get(f"/api/students/{self.student.pk}/export/")
        self.assertEqual(response.status_code, 404)
        self.assertFalse(SecurityAuditEvent.objects.filter(action="student.data.export").exists())

    def test_assigned_staff_can_export_only_assigned_student_data(self):
        self.client.force_authenticate(user=self.staff)
        response = self.client.get(f"/api/students/{self.student.pk}/export/")
        self.assertEqual(response.status_code, 200)
        event = SecurityAuditEvent.objects.get(action="student.data.export")
        self.assertEqual(event.consultancy_id, self.consultancy.id)
        self.assertEqual(event.actor_id, self.staff.id)

    def test_export_does_not_include_private_document_urls_or_internal_notes(self):
        self.student.notes = "Internal counselling note must not leak"
        self.student.save(update_fields=["notes"])
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(f"/api/students/{self.student.pk}/export/")
        body = response.content.decode()
        self.assertEqual(response.status_code, 200)
        self.assertNotIn("Internal counselling note", body)
        self.assertNotIn("private/passport", body)
        self.assertNotIn("storage.example.test", body)

    def test_document_serializer_never_returns_storage_url_or_provider_id(self):
        data = StudentDocumentSerializer(self.document).data
        self.assertNotIn("file_url", data)
        self.assertNotIn("public_id", data)
        self.assertIn("download_url", data)
        self.assertIn(f"/api/documents/{self.document.pk}/download/", data["download_url"])

    def test_application_checklist_serializer_never_returns_provider_storage_details(self):
        country = Country.objects.create(name="Canada", code="CA", description="Test country")
        template = CountryDocumentTemplate.objects.create(country=country, name="Canada checklist")
        requirement_template = CountryDocumentRequirement.objects.create(
            template=template,
            document_type="Passport",
            label="Passport",
            order=1,
        )
        application = Application.objects.create(
            student=self.student,
            university_name="Test University",
            course_name="Computer Science",
            country=country,
            country_name="Canada",
        )
        requirement, _ = ApplicationDocumentRequirement.objects.get_or_create(
            application=application,
            template=template,
            document_type="Passport",
            defaults={
                "template_requirement": requirement_template,
                "label": "Passport",
                "order": 1,
            },
        )
        requirement.student_document = self.document
        requirement.save(update_fields=["student_document", "updated_at"])

        data = ApplicationDocumentRequirementSerializer(requirement).data
        self.assertNotIn("file_url", data["document"])
        self.assertNotIn("public_id", data["document"])
        self.assertIn(f"/api/documents/{self.document.pk}/download/", data["document"]["download_url"])

    def test_offer_serializer_never_returns_provider_storage_details(self):
        application = Application.objects.create(
            student=self.student,
            university_name="Test University",
            course_name="Computer Science",
        )
        offer = ApplicationOffer.objects.create(
            application=application,
            offer_document=self.document,
        )

        data = ApplicationOfferSerializer(offer).data
        self.assertNotIn("file_url", data["offer_document_detail"])
        self.assertNotIn("public_id", data["offer_document_detail"])
        self.assertIn(f"/api/documents/{self.document.pk}/download/", data["offer_document_detail"]["download_url"])
        self.assertNotIn("https://storage.example.test", str(data))

    def test_unauthenticated_download_is_denied(self):
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertIn(response.status_code, (401, 403))

    def test_student_can_request_own_document_but_delivery_fails_closed(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data["error"], "This legacy document must be migrated before secure download.")
        self.assertIn("no-store", response["Cache-Control"])
        event = SecurityAuditEvent.objects.get(action='student.document.download')
        self.assertEqual(event.outcome, 'failure')
        self.assertEqual(event.metadata, {'reason_code': 'legacy_storage_not_migrated'})

    def test_student_cannot_request_another_students_document(self):
        self.client.force_authenticate(user=self.other_student_user)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 404)
        event = SecurityAuditEvent.objects.get(action='student.document.download')
        self.assertEqual(event.outcome, 'denied')
        self.assertEqual(event.consultancy_id, self.consultancy.id)

    def test_assigned_staff_is_authorized_but_endpoint_fails_closed(self):
        self.client.force_authenticate(user=self.staff)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 503)

    def test_unassigned_staff_cannot_request_document(self):
        unassigned = User.objects.create_user(username="private_doc_unassigned", password="pass")
        attach_test_membership(unassigned, role="staff")
        self.client.force_authenticate(user=unassigned)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 404)

    def test_other_tenant_cannot_request_document(self):
        other_tenant = Consultancy.objects.create(name="Other Consultancy", slug="other-private-doc-tenant")
        other_staff = User.objects.create_user(username="private_doc_other_tenant_staff", password="pass")
        ConsultancyMembership.objects.create(
            consultancy=other_tenant, user=other_staff, role="admin", is_active=True
        )
        self.client.force_authenticate(user=other_staff)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 404)

    def test_tenant_admin_is_authorized_but_endpoint_fails_closed(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 503)

    def test_legacy_document_is_never_redirected_to_its_stored_url(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get(f"/api/documents/{self.document.pk}/download/")
        self.assertEqual(response.status_code, 503)
        self.assertNotIn("Location", response)
        self.assertNotIn("storage.example.test", str(response.data))

    def test_authenticated_document_gets_short_lived_signed_download_url(self):
        self.document.storage_type = "authenticated"
        self.document.save(update_fields=["storage_type"])
        self.client.force_authenticate(user=self.student_user)
        with patch(
            "api.cloudinary_service.generate_private_document_download_url",
            return_value="https://api.cloudinary.com/signed/temporary-download",
        ) as generate:
            response = self.client.get(f"/api/documents/{self.document.pk}/download/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["download_url"], "https://api.cloudinary.com/signed/temporary-download")
        self.assertEqual(response.data["expires_in_seconds"], 300)
        self.assertIn("no-store", response["Cache-Control"])
        self.assertEqual(response["Referrer-Policy"], "no-referrer")
        event = SecurityAuditEvent.objects.get(action='student.document.download')
        self.assertEqual(event.outcome, 'success')
        self.assertEqual(event.actor_id, self.student_user.id)
        self.assertEqual(event.target_id, str(self.document.id))
        generate.assert_called_once_with(
            self.document.public_id,
            self.document.file_name,
            expires_in_seconds=300,
        )

    def test_authenticated_download_provider_failure_fails_closed(self):
        self.document.storage_type = "authenticated"
        self.document.save(update_fields=["storage_type"])
        self.client.force_authenticate(user=self.student_user)
        with patch(
            "api.cloudinary_service.generate_private_document_download_url",
            side_effect=RuntimeError("provider unavailable"),
        ):
            response = self.client.get(f"/api/documents/{self.document.pk}/download/")

        self.assertEqual(response.status_code, 503)
        self.assertNotIn("download_url", response.data)
        self.assertIn("no-store", response["Cache-Control"])
        event = SecurityAuditEvent.objects.get(action='student.document.download')
        self.assertEqual(event.outcome, 'failure')
        self.assertEqual(event.metadata, {'reason_code': 'secure_delivery_unavailable'})
