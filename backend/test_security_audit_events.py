import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "aiec.settings")

import django
django.setup()

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase
from rest_framework.test import APIClient, APIRequestFactory, force_authenticate

from api.models import Consultancy, ConsultancyMembership, SecurityAuditEvent
from api.views import _write_security_audit_event
from test_tenancy_helpers import attach_test_membership


class SecurityAuditEventTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.admin = User.objects.create_user(username="audit_admin", password="test-pass")
        self.staff = User.objects.create_user(username="audit_staff", password="test-pass")
        self.admin_membership = attach_test_membership(self.admin, role="admin")
        self.staff_membership = attach_test_membership(self.staff, role="staff")
        self.consultancy = self.admin_membership.consultancy

    def test_admin_sees_only_events_from_active_tenant(self):
        own = SecurityAuditEvent.objects.create(
            consultancy=self.consultancy,
            actor=self.admin,
            action="student.document.download",
            target_type="student_document",
            target_id="42",
            outcome="success",
            metadata={"source": "student_portal"},
        )
        other_tenant = Consultancy.objects.create(
            name="Audit Other Tenant", slug="audit-other-tenant"
        )
        SecurityAuditEvent.objects.create(
            consultancy=other_tenant,
            actor=self.admin,
            action="secret.other_tenant.event",
            target_type="student",
            target_id="999",
            outcome="success",
        )

        self.client.force_authenticate(user=self.admin)
        response = self.client.get("/api/security/audit-events/")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Cache-Control"], "no-store, private")
        returned_ids = [row["id"] for row in response.data["results"]]
        self.assertEqual(returned_ids, [own.pk])
        self.assertNotContains(response, "secret.other_tenant.event")

    def test_staff_cannot_read_audit_log(self):
        self.client.force_authenticate(user=self.staff)
        response = self.client.get("/api/security/audit-events/")
        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_cannot_read_audit_log(self):
        response = self.client.get("/api/security/audit-events/")
        self.assertIn(response.status_code, (401, 403))

    def test_action_filter_is_applied_and_validated(self):
        SecurityAuditEvent.objects.create(
            consultancy=self.consultancy,
            action="student.export.requested",
            outcome="requested",
        )
        SecurityAuditEvent.objects.create(
            consultancy=self.consultancy,
            action="student.document.download",
            outcome="success",
        )
        self.client.force_authenticate(user=self.admin)

        response = self.client.get(
            "/api/security/audit-events/?action=student.export.requested"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            [row["action"] for row in response.data["results"]],
            ["student.export.requested"],
        )

        invalid = self.client.get(
            "/api/security/audit-events/?action=" + ("x" * 65)
        )
        self.assertEqual(invalid.status_code, 400)

    def test_audit_writer_filters_unapproved_metadata(self):
        factory = APIRequestFactory()
        request = factory.post("/api/sensitive-action/")
        force_authenticate(request, user=self.admin)

        event = _write_security_audit_event(
            request,
            action="student.export.requested",
            outcome="requested",
            target_type="student",
            target_id=123,
            metadata={
                "source": "admin_portal",
                "reason_code": "user_requested",
                "password": "must-not-be-stored",
                "signed_url": "https://secret.example.test/token",
                "changed_fields": ["email", "phone"],
                "unexpected": {"secret": "value"},
            },
        )

        self.assertEqual(
            event.metadata,
            {
                "source": "admin_portal",
                "reason_code": "user_requested",
                "changed_fields": ["email", "phone"],
            },
        )
        self.assertNotIn("password", str(event.metadata))
        self.assertNotIn("signed_url", str(event.metadata))

    def test_audit_events_reject_model_level_update_and_delete(self):
        event = SecurityAuditEvent.objects.create(
            consultancy=self.consultancy,
            action="student.data.view",
            outcome="success",
        )
        event.action = "tampered"
        with self.assertRaises(ValidationError):
            event.save()
        with self.assertRaises(ValidationError):
            event.delete()

    def test_missing_tenant_membership_cannot_write_audit_event(self):
        outsider = User.objects.create_user(username="audit_outsider", password="test-pass")
        request = APIRequestFactory().post("/api/sensitive-action/")
        force_authenticate(request, user=outsider)
        event = _write_security_audit_event(
            request,
            action="student.export.requested",
            outcome="requested",
        )
        self.assertIsNone(event)
