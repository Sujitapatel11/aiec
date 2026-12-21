from datetime import timedelta
from unittest.mock import patch
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid

from django.conf import settings
from django.contrib.auth.hashers import make_password
from django.contrib.auth.models import User
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.test import TestCase, override_settings
from django.test.utils import override_settings as temporary_settings
from django.utils import timezone
from rest_framework.test import APIClient

from accounts.models import AccountQuerySet, ActionToken, AuditEvent, PlatformAccount
from accounts.services import AccountConflict, issue_action_token, register_owner, token_digest
from sites.models import Site
from tenants.models import Membership, ProvisionRequest, SlugConflict, Tenant, WorkspaceConflict
from tenants.services import provision

# Unpredictable fixtures, never copied from a real customer or AIEC.
PASSWORD = 'U9r!verse-Frost-Meadow-2026'
NEW_PASSWORD = 'C4l!m-Signal-Birch-Harbor-2026'


class PlatformFixture(TestCase):
    def setUp(self):
        self.client = APIClient(enforce_csrf_checks=True)
        self.other = APIClient(enforce_csrf_checks=True)
        self.email = f'owner-{uuid.uuid4().hex}@example.test'

    def post(self, url, body=None, client=None):
        return (client or self.client).post('/api/' + url, body or {}, format='json')

    def register(self, email=..., password=PASSWORD, key=None, client=None):
        # Preserve explicit missing, empty, and null values when testing validation.
        body = {'password': password, 'request_key': uuid.uuid4().hex if key is None else key}
        if email is ...:
            body['email'] = self.email
        elif email is not None:
            body['email'] = email
        return self.post('auth/register', body, client)

    def account(self, email=None, verified=True, password=PASSWORD, status='active'):
        account = PlatformAccount.objects.platform_only().filter(email=email or self.email).first()
        if account:
            return account
        return PlatformAccount.objects.create(email=email or self.email, password=make_password(password),
                                               email_verified_at=timezone.now() if verified else None, account_status=status)

    def signin(self, email=None, password=PASSWORD, client=None):
        client = client or self.client
        response = self.post('auth/sign-in', {'email': email or self.email, 'password': password}, client)
        self.assertEqual(response.status_code, 200, response.data)
        client.defaults['HTTP_X_CSRFTOKEN'] = response.cookies[settings.CSRF_COOKIE_NAME].value
        return response

    def workspace(self, owner=None, slug=None, key=None):
        return provision(owner or self.account(), None, 'Synthetic Consultancy', slug or 'test-' + uuid.uuid4().hex[:12],
                         'Asia/Kolkata', key or uuid.uuid4())[0]

    def other_owner(self):
        other_email = f'other-{uuid.uuid4().hex}@example.test'
        self.account(other_email)
        self.signin(other_email, client=self.other)
        return other_email


class AccountLifecycleTests(PlatformFixture):
    def test_register_requires_normalized_unique_email_and_strong_password(self):
        for bad in ('not-an-email', 'a@b', '', '   ', 3, None):
            with self.subTest(email=bad):
                response = self.register(email=bad)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data['error']['code'], 'invalid_input')
        missing = {'password': PASSWORD, 'request_key': uuid.uuid4().hex}
        self.assertEqual(self.post('auth/register', missing).status_code, 400)
        for password in ('short', '123456789012345', 'password123456', 'a' * 1025, None):
            with self.subTest(password=password):
                response = self.register(password=password)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data['error']['code'], 'invalid_input')
        self.assertFalse(PlatformAccount.objects.exists())
        response = self.register(email='OWNER-NAME@EXAMPLE.test')
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.data['created'])
        self.assertEqual(response.data['account']['email'], 'owner-name@example.test')
        account = PlatformAccount.objects.get()
        self.assertEqual(account.email, 'owner-name@example.test')
        self.assertFalse(account.check_password('irrelevant'))
        # Registration stores the password using the application's PBKDF2 policy.
        self.assertTrue(account.check_password(PASSWORD))
        self.assertTrue(account.password.startswith('pbkdf2_sha256$'))
        self.assertFalse(response.cookies.get('urminexus_session'))
        self.assertNotIn(PASSWORD, response.content.decode())
        self.assertEqual(self.register(email='OWNER-NAME@example.test').status_code, 409)
        self.assertEqual(PlatformAccount.objects.count(), 1)
        self.assertEqual(AuditEvent.objects.filter(action='account.registered').count(), 1)

    def test_registration_requires_every_mandatory_field_and_strong_password_at_service_boundary(self):
        key = uuid.uuid4().hex
        cases = [(None, PASSWORD, key), ('', PASSWORD, key), ('   ', PASSWORD, key), ('invalid', PASSWORD, key),
                 (self.email, None, key), (self.email, '', key), (self.email, PASSWORD, None),
                 (self.email, PASSWORD, ''), (self.email, PASSWORD, 'bad key')]
        for email, password, request_key in cases:
            with self.subTest(email=email, password=password, request_key=request_key):
                with self.assertRaises(ValueError):
                    register_owner(email, password, request_key)
        for field in ('email', 'password', 'request_key'):
            with self.subTest(missing=field):
                body = {'email': self.email, 'password': PASSWORD, 'request_key': key}
                del body[field]
                self.assertEqual(self.post('auth/register', body).status_code, 400)
        self.assertEqual(self.post('auth/register', []).status_code, 400)
        self.assertFalse(PlatformAccount.objects.exists())
        self.assertFalse(Tenant.objects.exists())

    def test_registration_duplicate_never_creates_or_alters_existing_account(self):
        first = self.register()
        self.assertEqual(first.status_code, 201)
        account = self.account()
        original_password = account.password
        self.assertTrue(account.check_password(PASSWORD))
        original_key = account.registration_key_digest
        self.assertEqual(self.register(email=self.email.upper()).status_code, 409)
        self.assertEqual(self.register(email=self.email, password=NEW_PASSWORD).status_code, 409)
        account.refresh_from_db()
        self.assertEqual((account.password, account.registration_key_digest), (original_password, original_key))
        self.assertEqual(PlatformAccount.objects.count(), 1)
        self.assertEqual(AuditEvent.objects.filter(action='account.registered').count(), 1)

    def test_registration_retry_reuses_only_matching_key_and_password(self):
        key = uuid.uuid4().hex
        first = self.register(key=key)
        again = self.register(key=key)
        self.assertEqual((first.status_code, again.status_code), (201, 200))
        self.assertFalse(again.data['created'])
        self.assertEqual(PlatformAccount.objects.count(), 1)
        changed = self.register(password=NEW_PASSWORD, key=key)
        self.assertEqual(changed.status_code, 409)
        self.assertEqual(self.register(key=key).status_code, 200)
        self.assertEqual(self.register(email='invalid', key=key).status_code, 400)
        account = self.account()
        with self.assertRaises(AccountConflict):
            register_owner(account.email, NEW_PASSWORD, key)
        self.assertTrue(account.check_password(PASSWORD))

    def test_registration_race_returns_the_committed_account(self):
        email = f'race-{uuid.uuid4().hex}@example.test'
        key = uuid.uuid4().hex
        key_digest = token_digest('registration:' + key)
        # Commit a competing winner with the real insert. On the normal path the service
        # sees that committed key; it must not create another account or reveal a conflict.
        winner = PlatformAccount.objects.create(email=email, password=make_password(PASSWORD),
                                                 registration_key_digest=key_digest)
        with patch.object(AccountQuerySet, 'create', side_effect=AssertionError('Must not insert')) as simulated:
            found, created = register_owner(email, PASSWORD, key)
            self.assertFalse(created)
            self.assertEqual(simulated.call_count, 0)
            self.assertEqual(found.pk, winner.pk)
            self.assertTrue(found.check_password(PASSWORD))
        with self.assertRaises(AccountConflict):
            register_owner(email, NEW_PASSWORD, key)
        with self.assertRaises(AccountConflict):
            register_owner('different@example.test', PASSWORD, key)
        with self.assertRaises(IntegrityError), transaction.atomic():
            PlatformAccount.objects.create(email=email, password=make_password(PASSWORD),
                                           registration_key_digest=uuid.uuid4().hex)
        self.assertEqual(PlatformAccount.objects.filter(email=email).count(), 1)

    def test_registration_insert_integrity_error_does_not_return_an_unrelated_account(self):
        email = f'race-{uuid.uuid4().hex}@example.test'
        key = uuid.uuid4().hex
        PlatformAccount.objects.create(email=email, password=make_password(PASSWORD),
                                       registration_key_digest=uuid.uuid4().hex)
        with patch.object(AccountQuerySet, 'create', side_effect=IntegrityError('simulated race')):
            with self.assertRaises(AccountConflict):
                register_owner(email, PASSWORD, key)
        self.assertEqual(PlatformAccount.objects.filter(email=email).count(), 1)

    def test_verification_is_digest_only_one_use_and_bounded(self):
        self.assertEqual(self.register().status_code, 201)
        self.assertEqual(self.post('auth/sign-in', {'email': self.email, 'password': PASSWORD}).status_code, 400)
        account = self.account()
        first = issue_action_token(account, 'verify')
        second = issue_action_token(account, 'verify')
        stored = ActionToken.objects.get(account=account)
        self.assertNotIn(first, stored.digest)
        self.assertNotEqual(stored.digest, second)
        self.assertEqual(len(stored.digest), 64)
        self.assertEqual(self.post('auth/verify-email', {'token': first}).status_code, 400)
        self.assertFalse(account.check_password('irrelevant'))
        account.refresh_from_db()
        self.assertIsNone(account.email_verified_at)
        self.assertEqual(self.post('auth/verify-email', {'token': second}).status_code, 200)
        account.refresh_from_db()
        self.assertIsNotNone(account.email_verified_at)
        self.assertEqual(self.post('auth/verify-email', {'token': second}).status_code, 400)
        self.assertFalse(ActionToken.objects.exists())
        self.assertEqual(AuditEvent.objects.filter(action='account.verified').count(), 1)
        expired = issue_action_token(account, 'reset', now=timezone.now() - timedelta(days=1))
        self.assertEqual(self.post('auth/reset-password', {'token': expired, 'new_password': NEW_PASSWORD}).status_code, 400)

    def test_login_logout_session_and_same_account_csrf(self):
        account = self.account()
        self.assertTrue(account.check_password(PASSWORD))
        self.assertEqual(self.post('auth/sign-in', {'email': self.email, 'password': 'Wrong-Password-12345'}).status_code, 400)
        self.assertEqual(self.client.get('/api/account').status_code, 403)
        response = self.signin()
        self.assertEqual(len(response.data['workspaces']), 0)
        self.assertNotIn('password', json.dumps(response.data).lower())
        csrf = response.cookies[settings.CSRF_COOKIE_NAME].value
        session_id = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        response = self.post('auth/sign-in', {'email': self.email, 'password': PASSWORD})
        csrf_headers = response.cookies[settings.CSRF_COOKIE_NAME].output().split('; ')
        self.assertIn('SameSite=Lax', csrf_headers)
        # These explicit test settings use non-Secure loopback cookies; Secure production
        # policy is checked separately in test_production_cookies_remain_secure.
        self.assertNotIn('Secure', csrf_headers)
        headers = response.cookies[settings.SESSION_COOKIE_NAME].output().split('; ')
        self.assertIn('HttpOnly', headers)
        self.assertIn('SameSite=Lax', headers)
        self.assertNotIn('Secure', headers)
        self.assertNotEqual(self.client.cookies[settings.SESSION_COOKIE_NAME].value, session_id)
        self.assertEqual(self.client.get('/api/account').status_code, 200)
        self.assertEqual(APIClient().get('/api/account').status_code, 403)
        del self.client.defaults['HTTP_X_CSRFTOKEN']
        self.assertEqual(self.post('auth/sign-out', {}).status_code, 403)
        self.assertEqual(self.post('auth/sign-out', {}, client=self.other).status_code, 403)
        self.client.defaults['HTTP_X_CSRFTOKEN'] = 'not-the-issued-token'
        self.assertEqual(self.post('auth/sign-out', {}).status_code, 403)
        self.client.defaults['HTTP_X_CSRFTOKEN'] = self.client.cookies[settings.CSRF_COOKIE_NAME].value
        self.assertEqual(self.post('auth/sign-out', {}).status_code, 200)
        self.assertNotEqual(self.client.cookies[settings.SESSION_COOKIE_NAME].value, session_id)
        self.assertEqual(self.client.get('/api/account').status_code, 403)
        self.assertEqual(self.post('auth/sign-out', {}).status_code, 403)
        # A second live session for the same account is revoked too, without affecting another.
        other_email = f'other-{uuid.uuid4().hex}@example.test'
        self.account(other_email)
        self.signin(client=self.other, email=other_email)
        second = APIClient(enforce_csrf_checks=True)
        self.signin()
        self.signin(client=second)
        csrf2 = second.cookies[settings.CSRF_COOKIE_NAME].value
        self.assertEqual(second.post('/api/auth/sign-out', {}, format='json', HTTP_X_CSRFTOKEN=csrf2).status_code, 200)
        self.assertEqual(self.client.get('/api/account').status_code, 403)
        self.assertEqual(self.other.get('/api/account').status_code, 200)

    def test_protected_routes_and_expired_sessions_deny_without_creating_data(self):
        self.account()
        for path in ('/api/account', f'/api/workspaces/{uuid.uuid4()}', f'/api/workspaces/{uuid.uuid4()}/site'):
            self.assertEqual(self.client.get(path).status_code, 403, path)
        self.assertEqual(self.post('auth/sign-out').status_code, 403)
        self.assertEqual(self.post('auth/resend-verification').status_code, 403)
        self.signin()
        self.assertEqual(self.client.get('/api/account').status_code, 200)
        Session.objects.update(expire_date=timezone.now() - timedelta(seconds=1))
        self.assertEqual(self.client.get('/api/account').status_code, 403)
        self.assertEqual(self.post('auth/sign-out').status_code, 403)
        self.assertEqual(Tenant.objects.count(), 0)

    def test_inactive_accounts_have_no_access_and_password_change_ends_sessions(self):
        self.account()
        self.assertEqual(self.post('auth/sign-in', {'email': self.email, 'password': PASSWORD}).status_code, 200)
        self.assertEqual(self.client.get('/api/account').status_code, 200)
        for status in ('suspended', 'deactivated'):
            PlatformAccount.objects.filter(email=self.email).update(account_status=status)
            self.assertEqual(self.client.get('/api/account').status_code, 403)
            self.assertEqual(self.post('auth/sign-in', {'email': self.email, 'password': PASSWORD}).status_code, 400)
        PlatformAccount.objects.filter(email=self.email).update(account_status='active')
        self.signin()
        self.signin(client=self.other)
        old_password = PASSWORD
        token = issue_action_token(self.account(), 'reset')
        self.assertEqual(self.post('auth/reset-password', {'token': token, 'new_password': NEW_PASSWORD}).status_code, 200)
        self.assertEqual(self.client.get('/api/account').status_code, 403)
        self.assertEqual(self.other.get('/api/account').status_code, 403)
        self.assertEqual(self.post('auth/sign-in', {'email': self.email, 'password': old_password}).status_code, 400)
        self.signin(password=NEW_PASSWORD)
        self.assertEqual(self.post('auth/reset-password', {'token': token, 'new_password': PASSWORD}).status_code, 400)
        self.account().refresh_from_db()
        self.assertTrue(self.account().check_password(NEW_PASSWORD))

    def test_recovery_request_is_generic_and_never_claims_email_delivery(self):
        self.account()
        unknown = self.post('auth/recovery', {'email': 'unknown@example.test'})
        known = self.post('auth/recovery', {'email': self.email})
        self.assertEqual((unknown.status_code, known.status_code), (503, 503))
        self.assertEqual(unknown.data, known.data)
        self.assertEqual(known.data['delivery'], 'unavailable')
        self.assertNotIn('token', known.data)
        self.assertFalse(ActionToken.objects.exists())

    @override_settings(MAIL_ENABLED=True)
    def test_outbound_mail_cannot_be_enabled_by_an_unsupported_override(self):
        account = self.account()
        provisioned = self.workspace(account, slug='retry-example')
        with patch('django.core.mail.send_mail', side_effect=AssertionError('Mail must not send')):
            result = self.post('auth/recovery', {'email': self.email})
            self.assertEqual(result.status_code, 503)
            self.assertEqual(result.data['delivery'], 'unavailable')
            # This override models unsupported mail wiring; local fallback is also disabled.
            self.assertEqual(self.post('auth/local-action-link', {'email': self.email}).status_code, 404)
        # A platform session alone is not the local recovery credential handoff.
        self.signin(client=self.other)
        with temporary_settings(DEBUG=True, TESTING=True, MAIL_ENABLED=False):
            denied = self.post('auth/local-action-link', {'email': self.email}, client=self.other)
            self.assertEqual(denied.status_code, 403)
            # Confirm the existing credential locally; no message is sent.
            local = APIClient(enforce_csrf_checks=True)
            # A local helper must not accept a forged account identifier without credentials.
            local.cookies[settings.SESSION_COOKIE_NAME] = 'not-a-real-session'
            forged = self.post('auth/local-action-link', {'email': self.email, 'password': PASSWORD}, local)
            self.assertEqual(forged.status_code, 403)
            local_response = self.post('auth/local-reset-session', {'email': self.email, 'password': PASSWORD}, local)
            self.assertEqual(local_response.status_code, 200, local_response.data)
            local.defaults['HTTP_X_CSRFTOKEN'] = local.cookies[settings.CSRF_COOKIE_NAME].value
            result = self.post('auth/local-action-link', {'email': self.email, 'password': PASSWORD}, client=local)
            self.assertEqual(result.status_code, 200, result.data)
            self.assertEqual(result.data['delivery'], 'not_sent')
            # The helper is not an anonymous token oracle, even in local testing.
            anonymous = APIClient(enforce_csrf_checks=True)
            response = self.post('auth/local-action-link', {'email': self.email}, anonymous)
            self.assertEqual(response.status_code, 403)
            result = self.post('auth/recovery', {'email': self.email})
            self.assertEqual(result.status_code, 503)
            self.assertEqual(result.data['delivery'], 'unavailable')
            # The local credential handoff is issued by the caller's explicit development
            # flow, never by the recovery endpoint or an anonymous request.
            self.assertTrue(ActionToken.objects.filter(account=account, action='reset').exists())
            self.assertEqual(provisioned.slug, 'retry-example')

    def test_local_link_helpers_are_disabled_for_shared_settings(self):
        self.account()
        with self.settings(DEBUG=False, TESTING=False):
            self.assertEqual(self.post('auth/local-action-link', {'email': self.email}).status_code, 404)
            self.assertEqual(self.post('auth/local-reset-session', {'email': self.email, 'password': PASSWORD}).status_code, 404)

    def test_legacy_users_never_authenticate_or_gain_workspace_access(self):
        self.assertEqual(self.post('auth/sign-in', {'email': 'legacy@example.test', 'password': 'known'}).status_code, 400)
        user = User.objects.create_user('legacy', 'legacy@example.test', 'known')
        self.assertEqual(self.post('auth/sign-in', {'email': user.email, 'password': 'known'}).status_code, 400)
        self.assertEqual(self.client.get('/api/account').status_code, 403)
        self.assertEqual(PlatformAccount.objects.count(), 0)


class TenantProvisioningTests(PlatformFixture):
    def provision_api(self, key=None, slug=None, client=None, name='Synthetic Consultancy', timezone_name='Asia/Kolkata'):
        return self.post('workspaces', {'name': name, 'slug': slug or 'test-' + uuid.uuid4().hex[:12],
                                       'timezone': timezone_name, 'request_key': str(key or uuid.uuid4())}, client)

    def test_registration_does_not_provision_and_verification_unlocks_one_workspace(self):
        first = self.register()
        self.assertEqual(first.status_code, 201)
        self.assertEqual(Tenant.objects.count(), 0)
        account = self.account()
        self.assertEqual(self.post('auth/sign-in', {'email': self.email, 'password': PASSWORD}).status_code, 400)
        token = issue_action_token(account, 'verify')
        self.assertEqual(self.post('auth/verify-email', {'token': token}).status_code, 200)
        self.signin()
        key = uuid.uuid4()
        first = self.provision_api(key=key)
        # The attempt reuses the original idempotency key even after its response was lost.
        again = self.provision_api(key=key)
        self.assertEqual((first.status_code, again.status_code), (201, 200), again.data)
        self.assertEqual(first.data['workspace']['id'], again.data['workspace']['id'])
        self.assertEqual(Tenant.objects.count(), 1)
        self.assertEqual(ProvisionRequest.objects.count(), 1)
        self.assertEqual(Membership.objects.filter(account=account, tenant__status='active', status='active').count(), 1)
        self.assertEqual(self.provision_api(key=key).data['created'], False)
        self.assertFalse(Site.objects.get().is_published)
        self.assertIsNone(Site.objects.get().published_content)
        self.assertIsNone(Site.objects.get().publication_version)
        self.assertIsNone(Site.objects.get().published_at)
        changed = self.provision_api(name='Changed details', slug='changed-details', key=key)
        self.assertEqual(changed.status_code, 200)
        self.assertFalse(changed.data['created'])
        self.assertEqual(changed.data['workspace']['id'], first.data['workspace']['id'])
        self.assertEqual(Tenant.objects.count(), 1)
        self.assertNotIn('AIEC', str(list(Tenant.objects.values_list('name', flat=True))))

    def test_bad_input_and_unavailable_timezone_commit_nothing(self):
        self.account()
        self.signin()
        bad = [('x', 'synthetic-ok'), ('A Consultancy', 'BadSlug'), ('A Consultancy', '-abc'), ('A Consultancy', 'abc--xyz'), ('A Consultancy', 'ab')]
        for name, slug in bad:
            with self.subTest(name=name, slug=slug):
                self.assertEqual(self.provision_api(name=name, slug=slug).status_code, 400)
        self.assertEqual(self.provision_api(timezone_name='Not/AZone').status_code, 400)
        self.assertEqual(self.provision_api(key='bad').status_code, 400)
        self.assertFalse(Tenant.objects.exists())
        self.assertFalse(Site.objects.exists())
        self.assertFalse(ProvisionRequest.objects.exists())

    def test_slug_collision_rolls_back_all_rows_and_does_not_reserve_slug(self):
        first = self.account()
        other = self.account(f'other-{uuid.uuid4().hex}@example.test')
        self.signin()
        self.signin(other.email, client=self.other)
        self.assertEqual(self.provision_api(slug='shared-example').status_code, 201)
        collision_key = uuid.uuid4()
        self.assertEqual(self.provision_api(slug='shared-example', client=self.other).status_code, 409)
        self.assertFalse(Membership.objects.filter(account=other).exists())
        self.assertEqual(Site.objects.filter(tenant__name='Synthetic Consultancy').exclude(tenant__memberships__account=first).count(), 0)
        self.assertEqual(Site.objects.filter(tenant__memberships__account=first).count(), 1)
        self.assertFalse(ProvisionRequest.objects.filter(account=other).exists())
        self.assertEqual(self.provision_api(slug='another-example', key=collision_key, client=self.other).status_code, 201)
        self.assertEqual(Tenant.objects.count(), 2)

    def test_each_provisioning_write_failure_rolls_back_the_workspace(self):
        account = self.account()
        self.signin()
        key = uuid.uuid4()
        targets = [Tenant.objects, Membership.objects, Site.objects, ProvisionRequest.objects, AuditEvent.objects]
        for manager in targets:
            operation = manager.create
            with self.subTest(model=manager.model.__name__), patch.object(manager, 'create', side_effect=IntegrityError('injected failure')):
                with self.assertRaises(WorkspaceConflict):
                    provision(account, None, 'Synthetic Consultancy', 'atomic-example', 'Asia/Kolkata', key)
                self.assertFalse(Tenant.objects.exists())
                self.assertFalse(Membership.objects.exists())
                self.assertFalse(Site.objects.exists())
                self.assertFalse(ProvisionRequest.objects.exists())
                self.assertFalse(AuditEvent.objects.filter(action='workspace.provisioned').exists())
        result = self.provision_api(key=key, slug='atomic-example')
        self.assertEqual(result.status_code, 201)
        self.assertEqual(Tenant.objects.count(), 1)

    def test_same_key_wrong_or_concurrent_intent_cannot_create_another_tenant(self):
        account = self.account()
        self.signin()
        key = uuid.uuid4()
        first = self.provision_api(key=key, slug='example-workspace')
        self.assertEqual(first.status_code, 201)
        self.assertEqual(self.provision_api(key=key, slug='other-workspace').status_code, 200)
        self.assertEqual(Tenant.objects.count(), 1)
        self.assertEqual(ProvisionRequest.objects.get().key, key)
        # A durable incomplete intent cannot create a new workspace on retry until it is reconciled.
        other = self.account(f'pending-{uuid.uuid4().hex}@example.test')
        ProvisionRequest.objects.create(account=other, key=uuid.uuid4())
        self.assertEqual(Tenant.objects.filter(memberships__account=other).count(), 0)
        with self.assertRaises(WorkspaceConflict):
            provision(other, None, 'Synthetic Consultancy', 'pending-example', 'UTC', uuid.uuid4())
        self.assertFalse(Membership.objects.filter(account=other).exists())
        self.assertFalse(Tenant.objects.filter(slug='pending-example').exists())
        self.assertEqual(Tenant.objects.count(), 1)

    def test_database_rejects_publication_and_duplicate_memberships(self):
        workspace = self.workspace()
        site = Site.objects.get(tenant=workspace)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Site.objects.filter(pk=site.pk).update(is_published=True)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Membership.objects.create(tenant=workspace, account=self.account(), role='owner')
        with self.assertRaises(IntegrityError), transaction.atomic():
            Membership.objects.create(tenant=self.workspace(self.account(f'role-{uuid.uuid4().hex}@example.test'), slug='role-check'),
                                      account=self.account(f'viewer-{uuid.uuid4().hex}@example.test'), role='viewer')

    def test_availability_never_leaks_tenant_identity(self):
        other_account = self.account(f'other-{uuid.uuid4().hex}@example.test')
        workspace = self.workspace(other_account, slug='example-taken')
        self.account()
        self.signin()
        # This account does not own workspace. Querying with another real UUID is neutral.
        url = f'workspaces/{workspace.pk}/availability?slug=example-taken'
        self.assertEqual(self.client.get('/api/' + url).status_code, 403)
        other = self.workspace(slug='another-owned')
        result = self.client.get(f'/api/workspaces/{other.pk}/availability?slug=example-taken')
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.data['slug'], 'example-taken')
        self.assertFalse(result.data['available'])
        self.assertNotIn(str(workspace.pk), json.dumps(result.data))
        public = self.client.get('/api/slug-availability?slug=example-taken')
        self.assertEqual(public.status_code, 200)
        self.assertFalse(public.data['available'])
        self.assertEqual(set(public.data), {'slug', 'available', 'suggestions'})


class TenantIsolationAndResumeTests(PlatformFixture):
    def setUp(self):
        super().setUp()
        self.account()
        self.tenant_a = self.workspace()
        self.signin()
        self.email_b = self.other_owner()
        self.tenant_b = self.workspace(self.account(self.email_b), slug='other-example')

    def test_workspace_lists_only_current_memberships_and_tenant_status_applies(self):
        response = self.client.get('/api/account')
        self.assertEqual([row['id'] for row in response.data['workspaces']], [str(self.tenant_a.pk)])
        self.assertEqual(self.other.get('/api/account').data['workspaces'][0]['id'], str(self.tenant_b.pk))
        Membership.objects.filter(tenant=self.tenant_a).update(status='suspended')
        self.assertEqual(self.client.get('/api/account').data['workspaces'], [])
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}').status_code, 403)
        Membership.objects.filter(tenant=self.tenant_a).update(status='active')
        Tenant.objects.filter(pk=self.tenant_a.pk).update(status='suspended')
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}').status_code, 403)
        Tenant.objects.filter(pk=self.tenant_a.pk).update(status='active')
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}').status_code, 200)

    def test_outsider_gets_neutral_forbidden_for_real_or_unknown_workspace(self):
        for value in (str(self.tenant_a.pk), str(uuid.uuid4()), 'not-a-uuid'):
            with self.subTest(workspace=value):
                response = self.other.get(f'/api/workspaces/{value}')
                self.assertEqual(response.status_code, 403)
                self.assertEqual(response.data['error']['code'], 'not_allowed')
                self.assertEqual(response.data['error']['message'], 'This action is not available for this account.')

    def test_cross_tenant_reads_and_writes_denied_and_other_owner_cannot_be_impersonated(self):
        fields = {'version': 0, 'brand_name': 'Changed draft', 'headline': 'Changed headline', 'summary': 'Changed copy'}
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_b.pk}').status_code, 403)
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_b.pk}/site').status_code, 403)
        self.assertEqual(self.client.put(f'/api/workspaces/{self.tenant_b.pk}/site', fields, format='json').status_code, 403)
        self.assertEqual(self.client.get('/api/workspaces/not-a-uuid').status_code, 403)
        self.assertEqual(self.client.get('/api/workspaces/not-a-uuid/site').status_code, 403)
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_b.pk}?tenant={self.tenant_a.pk}').status_code, 403)
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}?tenant={self.tenant_b.pk}').status_code, 200)
        site_b = Site.objects.get(tenant=self.tenant_b)
        self.assertEqual(site_b.content['brand']['name'], 'Synthetic Consultancy')
        self.assertEqual(site_b.version, 0)
        self.assertEqual(self.other.get(f'/api/workspaces/{self.tenant_a.pk}').status_code, 403)
        # Account without membership is denied both read and write, even with a real tenant ID.
        outsider_email = f'outside-{uuid.uuid4().hex}@example.test'
        outsider = APIClient(enforce_csrf_checks=True)
        self.account(outsider_email)
        self.signin(outsider_email, client=outsider)
        self.assertEqual(outsider.get(f'/api/workspaces/{self.tenant_a.pk}').status_code, 403)
        self.assertEqual(outsider.put(f'/api/workspaces/{self.tenant_a.pk}/site', fields, format='json').status_code, 403)
        Membership.objects.filter(tenant=self.tenant_b).update(status='revoked')
        self.assertEqual(self.other.get(f'/api/workspaces/{self.tenant_b.pk}').status_code, 403)
        self.assertEqual(self.other.put(f'/api/workspaces/{self.tenant_b.pk}/site', fields, format='json').status_code, 403)

    def test_owner_membership_of_other_tenant_does_not_grant_authority_over_this_one(self):
        outsider_email = f'outsider-{uuid.uuid4().hex}@example.test'
        outsider_account = self.account(outsider_email)
        self.signin(outsider_email, client=self.other)
        Membership.objects.create(tenant=self.tenant_b, account=outsider_account, role='owner')
        self.assertEqual(self.other.get(f'/api/workspaces/{self.tenant_a.pk}').status_code, 403)
        self.assertEqual(self.other.get(f'/api/workspaces/{self.tenant_b.pk}').status_code, 200)

    def test_draft_persistence_resume_optimistic_version_and_no_false_publication(self):
        url = f'/api/workspaces/{self.tenant_a.pk}/site'
        first = self.client.get(url)
        self.assertFalse(first.data['published'])
        self.assertTrue(first.data['preview']['available'])
        self.assertEqual(self.other.get(url + '/preview').status_code, 403)
        self.assertEqual(first.data['builder'], {'templates': 'available', 'media': 'links_only', 'colors': 'available'})
        fields = {'version': 0, 'brand_name': 'A saved consultancy', 'headline': 'A saved headline', 'summary': 'A saved introduction.'}
        saved = self.client.put(url, fields, format='json')
        self.assertEqual(saved.status_code, 200)
        self.assertEqual(saved.data['version'], 1)
        self.assertFalse(saved.data['published'])
        self.assertEqual(saved.data['publication_state'], 'draft')
        self.assertIsNone(Site.objects.get(tenant=self.tenant_a).published_content)
        # Resume through a fresh sign-in; there is no browser-local draft storage.
        fresh = APIClient(enforce_csrf_checks=True)
        self.signin(client=fresh)
        resumed = fresh.get(url)
        self.assertEqual(resumed.data['brand']['name'], 'A saved consultancy')
        self.assertEqual(resumed.data['home']['headline'], 'A saved headline')
        self.assertEqual(resumed.data['version'], 1)
        stale = fresh.put(url, {**fields, 'brand_name': 'Stale copy'}, format='json')
        self.assertEqual(stale.status_code, 409)
        self.assertEqual(stale.data['error']['code'], 'draft_conflict')
        self.assertEqual(self.client.get(url).data['brand']['name'], 'A saved consultancy')
        rejected = [dict(fields, version=1, is_published=True), dict(fields, version=1, publication_state='published'),
                    dict(fields, version=1, html='<script>bad()</script>'), dict(fields, version=1, template='invented')]
        for body in rejected:
            with self.subTest(fields=set(body)):
                self.assertEqual(self.client.put(url, body, format='json').status_code, 400)
        unchanged = self.client.get(url).data
        self.assertEqual(unchanged['version'], 1)
        self.assertFalse(unchanged['published'])
        self.assertEqual(Site.objects.get(tenant=self.tenant_b).version, 0)

    def test_shared_slug_availability_is_authoritative_and_no_cross_tenant_conflicts(self):
        result = self.client.get(f'/api/workspaces/{self.tenant_a.pk}/availability?slug=other-example')
        self.assertEqual(result.status_code, 200)
        self.assertFalse(result.data['available'])
        self.assertTrue(result.data['suggestions'])
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}/availability?slug=unused-example').data['available'], True)
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}/availability?slug=INVALID').status_code, 400)

    def test_csrf_is_required_for_cross_origin_or_tokenless_draft_writes(self):
        url = f'/api/workspaces/{self.tenant_a.pk}/site'
        fields = {'version': 0, 'brand_name': 'Must not save', 'headline': '', 'summary': ''}
        # This fixture signed in via the helper; omit its saved header to model a tokenless write.
        del self.client.defaults['HTTP_X_CSRFTOKEN']
        self.assertEqual(self.client.put(url, fields, format='json').status_code, 403)
        self.assertEqual(Site.objects.get(tenant=self.tenant_a).version, 0)
        csrf = self.client.cookies[settings.CSRF_COOKIE_NAME].value
        self.client.defaults['HTTP_X_CSRFTOKEN'] = 'not-the-issued-token'
        self.assertEqual(self.client.put(url, fields, format='json').status_code, 403)
        self.assertEqual(Site.objects.get(tenant=self.tenant_a).version, 0)
        self.client.defaults['HTTP_X_CSRFTOKEN'] = csrf
        self.assertEqual(self.client.put(url, fields, format='json').status_code, 200)
        self.assertEqual(Site.objects.get(tenant=self.tenant_a).version, 1)
        self.assertEqual(self.client.put(url, fields, format='json', HTTP_ORIGIN='https://untrusted.example').status_code, 403)
        self.assertEqual(Site.objects.get(tenant=self.tenant_a).version, 1)


class MigrationAndBoundaryTests(PlatformFixture):
    def test_new_app_migrations_are_compatible_without_existing_ai_ec_tables(self):
        # TestCase's database is fresh. Read-only schema and migration consistency checks.
        call_command('migrate', '--check', verbosity=0)
        call_command('makemigrations', 'accounts', 'tenants', 'sites', '--check', '--dry-run', verbosity=0)
        tables = set(connection.introspection.table_names())
        self.assertTrue({'accounts_platformaccount', 'accounts_auditevent', 'tenants_tenant', 'tenants_membership',
                         'sites_site', 'django_session'} <= tables)
        for table in tables:
            self.assertFalse(table.startswith(('api_', 'aiec_')), table)
        with self.assertRaises(DatabaseError), transaction.atomic():
            PlatformAccount.objects.create(email='x@example.test', password='x')
            PlatformAccount.objects.create(email='x@example.test', password='y')

    def test_settings_fail_closed_without_required_environment(self):
        backend = Path(settings.BASE_DIR)
        env = {key: value for key, value in os.environ.items() if key not in {'SECRET_KEY', 'DEBUG', 'DATABASE_URL', 'PLATFORM_TESTING', 'DJANGO_SETTINGS_MODULE'}}
        result = subprocess.run([sys.executable, '-c', 'import nexus.settings'], cwd=backend, env=env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('Set SECRET_KEY', result.stderr)

    def test_production_cookies_remain_secure_without_weakening_test_transport(self):
        backend = Path(settings.BASE_DIR)
        env = {key: value for key, value in os.environ.items() if key not in {'DJANGO_SETTINGS_MODULE', 'DEBUG', 'SECRET_KEY', 'DATABASE_URL', 'PLATFORM_TESTING', 'SECURE_SSL_REDIRECT', 'PLATFORM_USE_ENV_DATABASE'}}
        env.update(SECRET_KEY='synthetic-production-config-only-' + uuid.uuid4().hex, DATABASE_URL='sqlite:///' + (backend / 'synthetic-config-check.sqlite3').as_posix())
        code = ('import json; from django.conf import settings; print(json.dumps('
                '[settings.SESSION_COOKIE_SECURE, settings.CSRF_COOKIE_SECURE, settings.SECURE_SSL_REDIRECT, '
                'settings.SESSION_COOKIE_HTTPONLY, settings.SESSION_COOKIE_SAMESITE, settings.CSRF_COOKIE_SAMESITE, settings.DEBUG]))')
        # Run both configurations in a subprocess with the same supplied long secret.
        env['DJANGO_SETTINGS_MODULE'] = 'nexus.settings'
        result = subprocess.run([sys.executable, '-c', code], cwd=backend, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [True, True, True, True, 'Lax', 'Lax', False])
        # The test module may define local plain-HTTP defaults, but must not change
        # the already imported production settings object.
        env['DJANGO_SETTINGS_MODULE'] = 'nexus.test_settings'
        code_test = ('import json; from django.conf import settings; import nexus.settings as production; '
                     'print(json.dumps([settings.DEBUG, settings.TESTING, settings.SESSION_COOKIE_SECURE, '
                     'settings.CSRF_COOKIE_SECURE, production.SESSION_COOKIE_SECURE, production.CSRF_COOKIE_SECURE]))')
        result = subprocess.run([sys.executable, '-c', code_test], cwd=backend, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [True, True, False, False, True, True])
        self.assertNotEqual(env['SECRET_KEY'], settings.SECRET_KEY)
        with temporary_settings(DEBUG=False, TESTING=False, SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True):
            self.account()
            response = self.signin()
            for cookie in (response.cookies[settings.SESSION_COOKIE_NAME], response.cookies[settings.CSRF_COOKIE_NAME]):
                headers = cookie.output().split('; ')
                self.assertIn('Secure', headers)
                self.assertIn('SameSite=Lax', headers)
            self.assertIn('HttpOnly', response.cookies[settings.SESSION_COOKIE_NAME].output().split('; '))
            self.assertEqual(self.client.get('/api/account', secure=True).status_code, 200)

    def test_existing_ai_ec_database_url_is_not_opened_or_rewritten(self):
        backend = Path(settings.BASE_DIR)
        env = dict(os.environ, SECRET_KEY='synthetic-test-key-' + uuid.uuid4().hex, DEBUG='False', PLATFORM_TESTING='1')
        env.pop('PLATFORM_USE_ENV_DATABASE', None)
        env['DATABASE_URL'] = 'sqlite:///' + (backend / 'local.sqlite3').as_posix()
        result = subprocess.run([sys.executable, '-c', 'from django.conf import settings; print(settings.DATABASES["default"]["NAME"])'], cwd=backend, env=env, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn('backend/db.sqlite3', result.stdout.replace('\\', '/'))
