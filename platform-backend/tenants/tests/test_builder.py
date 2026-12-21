"""Website Builder end-to-end tests: template seeding, independent draft edits,
preview, publish/unpublish, public tenant resolution and cross-tenant isolation."""
import copy
import json
import uuid

from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase, override_settings
from rest_framework.test import APIClient

from accounts.tests.test_platform import PlatformFixture
from sites.models import Site
from sites.templates import AIEC_TEMPLATE, seed_content, template_for
from tenants.models import Tenant


@override_settings(SITE_PUBLIC_ENABLED=True)
class BuilderFixture(PlatformFixture):
    def setUp(self):
        super().setUp()
        self.account()
        self.tenant_a = self.workspace(slug='alpha-consultancy')
        self.signin()
        self.email_b = self.other_owner()
        self.tenant_b = self.workspace(self.account(self.email_b), slug='beta-consultancy')

    def site(self, tenant):
        return Site.objects.get(tenant=tenant)

    def draft(self, tenant):
        return copy.deepcopy(self.site(tenant).content)

    def save(self, tenant, content, version=None, client=None):
        client = client or self.client
        version = self.site(tenant).version if version is None else version
        return client.put(f'/api/workspaces/{tenant.pk}/site', {'version': version, 'content': content}, format='json')

    def publish(self, tenant, action='publish', client=None):
        return (client or self.client).post(f'/api/workspaces/{tenant.pk}/site/publish', {'action': action}, format='json')


class TemplateSeedingTests(BuilderFixture):
    def test_new_consultancy_starts_with_the_aiec_style_template(self):
        site = self.site(self.tenant_a)
        self.assertEqual(site.template_key, 'aiec-classic')
        self.assertEqual(site.template_version, AIEC_TEMPLATE['version'])
        content = site.content
        # AIEC landing structure: hero + stats, about, process, countries, services, assessment, testimonials, contact.
        self.assertEqual(content['section_order'],
                         ['hero', 'about', 'process', 'countries', 'services', 'assessment', 'testimonials', 'contact'])
        self.assertEqual(len(content['hero']['stats']), 4)
        self.assertEqual(len(content['process']['steps']), 6)
        self.assertEqual(len(content['services']['items']), 6)
        self.assertEqual(len(content['countries']['items']), 4)
        self.assertEqual(content['theme']['primary'].lower(), '#0c3b5e')
        self.assertEqual(content['theme']['accent'].lower(), '#d9232d')
        # Neutral, tenant-owned identity: the consultancy's own name, no AIEC brand or contact data.
        self.assertEqual(content['brand']['name'], 'Synthetic Consultancy')
        self.assertNotIn('AIEC', json.dumps(content))
        self.assertNotIn('aaradhyainternationaleducation', json.dumps(content))
        self.assertNotIn('9802020575', json.dumps(content))

    def test_template_switch_keeps_existing_content_and_updates_only_the_template_theme(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Alpha Existing Brand'
        draft['hero']['title'] = 'Keep this custom headline'
        draft['about']['body'] = 'Keep this consultancy introduction.'
        draft['template_key'] = 'minimal-slate'
        draft['template_version'] = 1
        draft['theme'] = copy.deepcopy(template_for('minimal-slate')['defaults']['theme'])
        response = self.save(self.tenant_a, draft)
        self.assertEqual(response.status_code, 200, response.data)
        site = self.site(self.tenant_a)
        self.assertEqual((site.template_key, site.template_version), ('minimal-slate', 1))
        self.assertEqual(site.content['brand']['name'], 'Alpha Existing Brand')
        self.assertEqual(site.content['hero']['title'], 'Keep this custom headline')
        self.assertEqual(site.content['about']['body'], 'Keep this consultancy introduction.')
        self.assertEqual(site.content['theme'], template_for('minimal-slate')['defaults']['theme'])
        self.assertEqual(self.site(self.tenant_b).template_key, 'aiec-classic')

    def test_template_catalogue_is_platform_owned_and_contains_no_tenant_data(self):
        response = self.client.get('/api/templates')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['default'], 'aiec-classic')
        self.assertEqual([row['key'] for row in response.data['templates']], ['aiec-classic', 'minimal-slate'])
        template = response.data['templates'][0]
        self.assertEqual((template['key'], template['version']), ('aiec-classic', 1))
        self.assertEqual(template['editable_sections'], template['section_order'])
        self.assertNotEqual(response.data['templates'][0]['defaults']['theme'],
                            response.data['templates'][1]['defaults']['theme'])
        self.assertNotIn('alpha-consultancy', json.dumps(response.data))
        self.assertNotIn('Synthetic Consultancy', json.dumps(response.data))


class IndependentCustomisationTests(BuilderFixture):
    def test_edits_to_one_site_never_affect_another_or_the_template(self):
        before_b = self.draft(self.tenant_b)
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Alpha Global Education'
        draft['hero']['title'] = 'Alpha opens doors worldwide'
        draft['hero']['highlight'] = 'worldwide'
        draft['hero']['stats'][0] = {'value': '120+', 'label': 'Students placed'}
        draft['services']['items'] = draft['services']['items'][:2]
        draft['_deleted'] = ['testimonials']
        content = {k: v for k, v in draft.items() if k != '_deleted'}
        content['section_order'] = [name for name in draft['section_order'] if name != 'testimonials']
        response = self.save(self.tenant_a, content)
        self.assertEqual(response.status_code, 200, response.data)

        saved_a = self.site(self.tenant_a)
        saved_b = self.site(self.tenant_b)
        self.assertEqual(saved_a.content['brand']['name'], 'Alpha Global Education')
        self.assertEqual(saved_a.content['hero']['title'], 'Alpha opens doors worldwide')
        self.assertEqual(saved_a.content['hero']['stats'][0]['value'], '120+')
        self.assertEqual(len(saved_a.content['services']['items']), 2)
        self.assertNotIn('testimonials', saved_a.content['section_order'])
        # Tenant B and the platform template are untouched.
        self.assertEqual(saved_b.content, before_b)
        self.assertEqual(saved_b.version, 0)
        self.assertEqual(saved_a.template_key, 'aiec-classic')
        self.assertEqual(AIEC_TEMPLATE['defaults']['brand']['name'], '')
        self.assertEqual(AIEC_TEMPLATE['defaults']['hero']['title'], 'Your Trusted Partner for Global Education')
        # A fresh site still starts from the template, not from tenant A's edits.
        fresh = seed_content('aiec-classic', 'Gamma')
        self.assertEqual(fresh['hero']['title'], 'Your Trusted Partner for Global Education')
        self.assertIn('testimonials', fresh['section_order'])

    def test_branding_theme_and_media_fields_are_editable_and_persist(self):
        draft = self.draft(self.tenant_a)
        draft['theme']['primary'] = '#112233'
        draft['theme']['accent'] = '#AA3300'
        draft['brand']['logo_url'] = 'https://cdn.example.test/logo.png'
        draft['brand']['contact_email'] = 'hello@alpha.test'
        draft['brand']['contact_phone'] = '+977 9800000000'
        draft['brand']['city'] = 'Pokhara'
        draft['hero']['image'] = 'https://cdn.example.test/hero.jpg'
        draft['hero']['stats'] = [{'value': '10+', 'label': 'Years'}]
        response = self.save(self.tenant_a, draft)
        self.assertEqual(response.status_code, 200, response.data)

        # Persisted across logout/login, read straight from the database.
        fresh = APIClient(enforce_csrf_checks=True)
        self.signin(client=fresh)
        resumed = fresh.get(f'/api/workspaces/{self.tenant_a.pk}/site')
        self.assertEqual(resumed.status_code, 200)
        content = resumed.data['content']
        self.assertEqual(content['theme']['primary'], '#112233')
        self.assertEqual(content['brand']['logo_url'], 'https://cdn.example.test/logo.png')
        self.assertEqual(content['brand']['contact_email'], 'hello@alpha.test')
        self.assertEqual(content['hero']['image'], 'https://cdn.example.test/hero.jpg')
        self.assertEqual(content['hero']['stats'], [{'value': '10+', 'label': 'Years'}])
        self.assertEqual(Site.objects.get(tenant=self.tenant_a).content['theme']['accent'], '#AA3300')

    def test_reorder_add_remove_sections_with_a_new_order_and_new_content(self):
        draft = self.draft(self.tenant_a)
        draft['section_order'] = ['hero', 'services', 'about', 'contact']
        draft['services']['items'] = [{'title': 'Only service', 'description': 'Added by the owner.'}]
        response = self.save(self.tenant_a, draft)
        self.assertEqual(response.status_code, 200, response.data)
        saved = self.site(self.tenant_a).content
        self.assertEqual(saved['section_order'], ['hero', 'services', 'about', 'contact'])
        self.assertEqual(saved['services']['items'], [{'title': 'Only service', 'description': 'Added by the owner.'}])
        # Sections removed from the order still exist in the draft (not deleted): restoring is a reorder.
        self.assertIn('process', saved)

    def test_invalid_content_is_rejected_with_the_specific_reason(self):
        draft = self.draft(self.tenant_a)
        cases = [
            ({**draft, 'theme': {**draft['theme'], 'primary': '#zzzzzz'}}, 'theme.primary'),
            ({**draft, 'section_order': ['hero', 'hero']}, 'listed twice'),
            ({**draft, 'section_order': ['hero', 'nope']}, 'unknown section'),
            ({**draft, 'brand': {**draft['brand'], 'name': 123}}, 'brand.name'),
            ({**draft, 'hero': {**draft['hero'], 'title': 'x' * 161}}, 'hero.title'),
            ({**draft, 'services': {**draft['services'], 'items': 'not-a-list'}}, 'services.items'),
            ({**draft, 'services': {**draft['services'], 'items': [{'title': 'a', 'description': 'b', 'evil': 'x'}]}}, 'unknown field'),
        ]
        for content, expected in cases:
            with self.subTest(expected=expected):
                response = self.save(self.tenant_a, content)
                self.assertEqual(response.status_code, 400, response.data)
                self.assertEqual(response.data['error']['code'], 'invalid_site')
                self.assertIn(expected, response.data['error']['message'])
                self.assertEqual(self.site(self.tenant_a).version, 0)


class PreviewPublishPublicTests(BuilderFixture):
    def test_preview_shows_the_saved_draft_to_the_owner_only(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Alpha Preview'
        draft['hero']['title'] = 'Previewed headline'
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        preview = self.client.get(f'/api/workspaces/{self.tenant_a.pk}/site/preview')
        self.assertEqual(preview.status_code, 200)
        self.assertEqual(preview.data['content']['hero']['title'], 'Previewed headline')
        self.assertTrue(preview.data['draft'])
        self.assertEqual(preview.data['slug'], 'alpha-consultancy')
        # Preview is authenticated and tenant-scoped.
        self.assertEqual(APIClient().get(f'/api/workspaces/{self.tenant_a.pk}/site/preview').status_code, 403)
        self.assertEqual(self.other.get(f'/api/workspaces/{self.tenant_a.pk}/site/preview').status_code, 403)

    def test_unpublished_site_is_not_public_until_publish(self):
        anon = APIClient()
        self.assertEqual(anon.get('/api/public/sites/alpha-consultancy').status_code, 404)
        self.assertEqual(self.client.get('/api/public/sites/alpha-consultancy').status_code, 404)

    def test_publish_makes_site_accessible_at_its_own_url_and_unpublish_removes_it(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Alpha Public'
        draft['hero']['title'] = 'Alpha is live'
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)

        published = self.publish(self.tenant_a, 'publish')
        self.assertEqual(published.status_code, 200, published.data)
        self.assertTrue(published.data['site']['published'])
        self.assertEqual(published.data['site']['publication_state'], 'published')
        self.assertTrue(published.data['public_url'].endswith('/sites/alpha-consultancy/'))
        self.assertIsNotNone(published.data['site']['published_at'])

        # Anonymous visitor reads the tenant's published snapshot at its own slug.
        anon = APIClient()
        public = anon.get('/api/public/sites/alpha-consultancy')
        self.assertEqual(public.status_code, 200)
        self.assertEqual(public.data['slug'], 'alpha-consultancy')
        self.assertEqual(public.data['content']['hero']['title'], 'Alpha is live')
        self.assertEqual(public.data['content']['brand']['name'], 'Alpha Public')
        # The other tenant is still a draft and not public.
        self.assertEqual(anon.get('/api/public/sites/beta-consultancy').status_code, 404)

        # Editing the draft after publish does not change the public snapshot until republish.
        draft2 = self.site(self.tenant_a).content
        draft2['hero']['title'] = 'Alpha second edition'
        self.assertEqual(self.save(self.tenant_a, draft2).status_code, 200)
        still = anon.get('/api/public/sites/alpha-consultancy')
        self.assertEqual(still.data['content']['hero']['title'], 'Alpha is live')
        self.assertEqual(self.publish(self.tenant_a, 'publish').status_code, 200)
        now = anon.get('/api/public/sites/alpha-consultancy')
        self.assertEqual(now.data['content']['hero']['title'], 'Alpha second edition')

        # Unpublish removes public access; the draft is still there.
        unpublished = self.publish(self.tenant_a, 'unpublish')
        self.assertEqual(unpublished.status_code, 200, unpublished.data)
        self.assertFalse(unpublished.data['site']['published'])
        self.assertEqual(anon.get('/api/public/sites/alpha-consultancy').status_code, 404)
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}/site').data['content']['hero']['title'],
                         'Alpha second edition')

    def test_published_site_is_independent_from_other_tenants_and_publishes_each_at_own_slug(self):
        draft_a = self.draft(self.tenant_a)
        draft_a['brand']['name'] = 'Alpha'
        draft_a['hero']['title'] = 'Alpha site'
        self.assertEqual(self.save(self.tenant_a, draft_a).status_code, 200)
        draft_b = self.draft(self.tenant_b)
        draft_b['brand']['name'] = 'Beta'
        draft_b['hero']['title'] = 'Beta site'
        self.assertEqual(self.save(self.tenant_b, draft_b, client=self.other).status_code, 200)
        self.assertEqual(self.publish(self.tenant_a, 'publish').status_code, 200)
        self.assertEqual(self.publish(self.tenant_b, 'publish', client=self.other).status_code, 200)

        anon = APIClient()
        a = anon.get('/api/public/sites/alpha-consultancy').data
        b = anon.get('/api/public/sites/beta-consultancy').data
        self.assertEqual(a['content']['hero']['title'], 'Alpha site')
        self.assertEqual(b['content']['hero']['title'], 'Beta site')
        # Names are not tenant identifiers: consultancies may share a display name.
        self.assertNotEqual(a['slug'], b['slug'])
        self.assertEqual(a['slug'], self.tenant_a.slug)
        self.assertEqual(b['slug'], self.tenant_b.slug)
        index = anon.get('/api/public/sites').data['sites']
        self.assertEqual({row['slug'] for row in index}, {'alpha-consultancy', 'beta-consultancy'})

        # Editing or unpublishing A never affects B.
        self.assertEqual(self.publish(self.tenant_a, 'unpublish').status_code, 200)
        self.assertEqual(anon.get('/api/public/sites/alpha-consultancy').status_code, 404)
        self.assertEqual(anon.get('/api/public/sites/beta-consultancy').status_code, 200)

    def test_publish_requires_a_site_name_and_valid_content(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = '   '
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        response = self.publish(self.tenant_a, 'publish')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data['error']['code'], 'invalid_site')
        self.assertIn('brand.name', response.data['error']['message'])
        self.assertFalse(self.site(self.tenant_a).is_published)
        self.assertEqual(self.publish(self.tenant_a, 'explode').status_code, 400)

    @override_settings(SITE_PUBLIC_ENABLED=False)
    def test_publication_disabled_fails_closed_without_mutating_the_draft(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Alpha'
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        response = self.publish(self.tenant_a, 'publish')
        self.assertEqual(response.status_code, 503)
        self.assertEqual(response.data['error']['code'], 'publication_unavailable')
        self.assertFalse(self.site(self.tenant_a).is_published)
        self.assertIsNone(self.site(self.tenant_a).published_content)
        self.assertEqual(self.site(self.tenant_a).content['brand']['name'], 'Alpha')
        self.assertEqual(APIClient().get('/api/public/sites/alpha-consultancy').status_code, 404)


class TenantIsolationBuilderTests(BuilderFixture):
    def test_unauthorized_users_cannot_edit_or_publish_another_tenants_website(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Hijacked'
        body = {'version': self.site(self.tenant_a).version, 'content': draft}
        outsider_email = f'outsider-{uuid.uuid4().hex}@example.test'
        self.account(outsider_email)
        outsider = APIClient(enforce_csrf_checks=True)
        self.signin(outsider_email, client=outsider)
        anonymous = APIClient(enforce_csrf_checks=True)

        for client in (self.other, outsider, anonymous):
            self.assertEqual(client.get(f'/api/workspaces/{self.tenant_a.pk}/site').status_code, 403)
            self.assertEqual(client.put(f'/api/workspaces/{self.tenant_a.pk}/site', body, format='json').status_code, 403)
            self.assertEqual(client.post(f'/api/workspaces/{self.tenant_a.pk}/site/publish',
                                         {'action': 'publish'}, format='json').status_code, 403)
            self.assertEqual(client.get(f'/api/workspaces/{self.tenant_a.pk}/site/preview').status_code, 403)
        self.assertEqual(self.site(self.tenant_a).version, 0)
        self.assertEqual(self.site(self.tenant_a).content['brand']['name'], 'Synthetic Consultancy')
        self.assertFalse(self.site(self.tenant_a).is_published)
        self.assertEqual(self.site(self.tenant_b).version, 0)

    def test_cross_tenant_public_snapshot_is_not_reachable_through_another_workspace(self):
        draft = self.draft(self.tenant_a)
        draft['brand']['name'] = 'Alpha'
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        self.assertEqual(self.publish(self.tenant_a, 'publish').status_code, 200)
        # Tenant B owner cannot read or republish A's site through A's workspace URL.
        self.assertEqual(self.other.get(f'/api/workspaces/{self.tenant_a.pk}/site').status_code, 403)
        self.assertEqual(self.other.post(f'/api/workspaces/{self.tenant_a.pk}/site/publish',
                                         {'action': 'unpublish'}, format='json').status_code, 403)
        self.assertTrue(self.site(self.tenant_a).is_published)
        # B's own public address still serves B's content, not A's.
        self.assertTrue(Tenant.objects.filter(pk=self.tenant_b.pk, site__is_published=False).exists())


class BuilderSecurityRegressionTests(BuilderFixture):
    def test_round_trip_document_and_pinned_metadata_are_enforced(self):
        draft = self.draft(self.tenant_a)
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        for key, value in [('schema_version', True), ('schema_version', 3), ('template_version', True),
                           ('template_version', 2), ('template_key', 'other-template')]:
            with self.subTest(key=key, value=value):
                invalid = copy.deepcopy(draft)
                invalid[key] = value
                self.assertEqual(self.save(self.tenant_a, invalid).status_code, 400)
                self.assertEqual(self.site(self.tenant_a).version, 1)

    def test_missing_and_malformed_sections_never_raise_a_server_error(self):
        draft = self.draft(self.tenant_a)
        for value in [None, [], 'not-an-object', 9]:
            invalid = copy.deepcopy(draft)
            invalid['hero'] = value
            self.assertEqual(self.save(self.tenant_a, invalid).status_code, 400)
        del draft['hero']
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 400)
        self.assertEqual(self.site(self.tenant_a).version, 0)

    def test_script_and_malformed_urls_are_rejected_without_any_write(self):
        for url in ['javascript:alert(1)', 'data:image/svg+xml,bad', '//evil.test',
                    'https://example.test:bad/', 'https://[invalid/', 'https://user:pass@example.test/',
                    'https://example.test:444/', '#contact', 'mailto:hello@example.test']:
            with self.subTest(url=url):
                draft = self.draft(self.tenant_a)
                draft['brand']['logo_url'] = url
                self.assertEqual(self.save(self.tenant_a, draft).status_code, 400)
                self.assertEqual(self.site(self.tenant_a).version, 0)

    def test_public_html_escapes_text_and_serves_only_the_published_snapshot(self):
        anon = APIClient()
        self.assertEqual(anon.get('/sites/alpha-consultancy/').status_code, 404)
        draft = self.draft(self.tenant_a)
        draft['hero']['title'] = '<script>alert("x")</script>'
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        self.assertEqual(self.publish(self.tenant_a).status_code, 200)
        page = anon.get('/sites/alpha-consultancy/')
        self.assertEqual(page.status_code, 200)
        self.assertTrue(page['Content-Type'].startswith('text/html'))
        self.assertIn('&lt;script&gt;', page.content.decode())
        self.assertNotIn('<script>', page.content.decode())
        self.assertIn("style-src 'nonce-", page['Content-Security-Policy'])
        self.assertIn('no-store', page['Cache-Control'])
        self.assertNotIn('urminexus_session', page.cookies)
        self.assertNotIn('legacy_content', page.content.decode())
        self.assertEqual(anon.get('/sites/beta-consultancy/').status_code, 404)
        draft['hero']['title'] = 'Private replacement headline'
        self.assertEqual(self.save(self.tenant_a, draft).status_code, 200)
        self.assertNotIn('Private replacement headline', anon.get('/sites/alpha-consultancy/').content.decode())
        self.assertEqual(self.publish(self.tenant_a, 'unpublish').status_code, 200)
        self.assertEqual(anon.get('/sites/alpha-consultancy/').status_code, 404)

    def test_publish_requires_csrf_and_cannot_accept_content_or_tenant_overrides(self):
        url = f'/api/workspaces/{self.tenant_a.pk}/site/publish'
        token = self.client.defaults.pop('HTTP_X_CSRFTOKEN')
        self.assertEqual(self.client.post(url, {'action': 'publish'}, format='json').status_code, 403)
        self.client.defaults['HTTP_X_CSRFTOKEN'] = token
        for body in [{'action': 'publish', 'tenant': str(self.tenant_b.pk)},
                     {'action': 'publish', 'content': self.draft(self.tenant_b)}, {'action': 'publish', 'version': 0}]:
            self.assertEqual(self.client.post(url, body, format='json').status_code, 400)
        self.assertFalse(self.site(self.tenant_a).is_published)
        self.assertFalse(self.site(self.tenant_b).is_published)

    def test_suspension_revokes_owner_and_public_access_immediately(self):
        self.assertEqual(self.publish(self.tenant_a).status_code, 200)
        Tenant.objects.filter(pk=self.tenant_a.pk).update(status='suspended')
        self.assertEqual(self.client.get(f'/api/workspaces/{self.tenant_a.pk}/site').status_code, 403)
        self.assertEqual(self.publish(self.tenant_a).status_code, 403)
        self.assertEqual(APIClient().get('/api/public/sites/alpha-consultancy').status_code, 404)
        self.assertEqual(APIClient().get('/sites/alpha-consultancy/').status_code, 404)

    @override_settings(SITE_PUBLIC_ENABLED=False)
    def test_disabled_public_html_does_not_disclose_draft_names(self):
        page = APIClient().get('/sites/alpha-consultancy/')
        self.assertEqual(page.status_code, 404)
        self.assertNotIn('Synthetic Consultancy', page.content.decode())


class BuilderMigrationTests(TransactionTestCase):
    def setUp(self):
        self.previous = [('sites', '0001_initial')]
        self.current = [('sites', '0002_site_template_and_publication')]
        executor = MigrationExecutor(connection)
        executor.migrate(self.previous)
        old_apps = executor.loader.project_state(self.previous).apps
        tenant = old_apps.get_model('tenants', 'Tenant').objects.create(name='Migration Example', slug='migration-example')
        self.original = {'brand': {'name': 'Preserved Brand'}, 'home': {'headline': 'Original headline', 'summary': 'Original summary'},
                         'unknown_legacy_value': {'document_reference': 'synthetic/private/reference'}}
        site = old_apps.get_model('sites', 'Site').objects.create(tenant=tenant, content=self.original, version=4)
        self.pk = site.pk
        executor = MigrationExecutor(connection)
        executor.migrate(self.current)
        self.apps = executor.loader.project_state(self.current).apps

    def tearDown(self):
        MigrationExecutor(connection).migrate(self.current)
        super().tearDown()

    def test_forward_archives_every_value_and_rollback_restores_exact_original(self):
        current_site = self.apps.get_model('sites', 'Site').objects.get(pk=self.pk)
        self.assertEqual(current_site.legacy_content, {'version': 4, 'content': self.original})
        self.assertEqual(current_site.content['brand']['name'], 'Preserved Brand')
        self.assertEqual(current_site.content['hero']['title'], 'Original headline')
        self.assertEqual(current_site.content['hero']['subtitle'], 'Original summary')
        self.assertFalse(current_site.is_published)
        executor = MigrationExecutor(connection)
        executor.migrate(self.previous)
        old_site = executor.loader.project_state(self.previous).apps.get_model('sites', 'Site').objects.get(pk=self.pk)
        self.assertEqual(old_site.content, self.original)
        self.assertEqual(old_site.version, 4)

    def test_downgrade_refuses_to_discard_post_migration_changes(self):
        current_sites = self.apps.get_model('sites', 'Site').objects
        current_sites.filter(pk=self.pk).update(version=5)
        with self.assertRaisesRegex(RuntimeError, 'post-migration changes'):
            MigrationExecutor(connection).migrate(self.previous)
        self.assertEqual(current_sites.get(pk=self.pk).version, 5)
