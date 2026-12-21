"""Opt-in real browser integration. Run this module explicitly with local test settings.

No mocked API, payment, email delivery or production accounts are used. The only
pre-seeded identity is a synthetic verified test account; signup/verification API
coverage remains in accounts.tests.test_platform.
"""
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import uuid

from django.test import LiveServerTestCase, override_settings
from django.utils import timezone
from playwright.sync_api import expect, sync_playwright

from accounts.models import PlatformAccount
from sites.models import Site
from tenants.models import Tenant


@override_settings(ALLOWED_HOSTS=['localhost', '127.0.0.1', 'testserver'], SITE_PUBLIC_ENABLED=True,
                   STATIC_URL='/static/', MEDIA_URL='/media/',
                   CSRF_TRUSTED_ORIGINS=['http://127.0.0.1:5173'])
class WebsiteBrowserTests(LiveServerTestCase):
    host = '127.0.0.1'

    def test_real_login_onboarding_builder_snapshot_and_unpublish(self):
        password = secrets.token_urlsafe(24)
        account = PlatformAccount(email=f'browser-{uuid.uuid4().hex}@example.test', email_verified_at=timezone.now())
        account.set_password(password)
        account.save()
        frontend = Path(__file__).resolve().parents[3] / 'platform-frontend'
        vite = frontend / 'node_modules/vite/bin/vite.js'
        self.assertTrue(vite.is_file(), 'Install the locked frontend dependencies first.')
        env = dict(os.environ, PLATFORM_LOCAL_API_URL=self.live_server_url, NO_COLOR='1')
        server = subprocess.Popen([shutil.which('node'), str(vite), 'preview', '--host', '127.0.0.1', '--port', '5173', '--strictPort'],
                                  cwd=frontend, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        try:
            ready = False
            for _ in range(30):
                line = server.stdout.readline()
                if not line:
                    break
                if 'http://127.0.0.1:5173' in line:
                    ready = True
                    break
            self.assertTrue(ready, 'The isolated Vite server did not start on loopback.')
            with sync_playwright() as p:
                # Windows uses the installed Edge; CI uses its pinned Chromium binary.
                browser = p.chromium.launch(headless=True, **({'channel': 'msedge'} if sys.platform == 'win32' else {}))
                try:
                    owner = browser.new_context(viewport={'width': 1366, 'height': 900})
                    page = owner.new_page()
                    errors = []
                    page.on('pageerror', lambda error: errors.append(str(error)))
                    page.goto('http://127.0.0.1:5173/sign-in')
                    page.get_by_label('Work email').fill(account.email)
                    page.get_by_label('Password', exact=True).fill(password)
                    page.get_by_role('button', name='Sign in', exact=True).click()
                    expect(page).to_have_url('http://127.0.0.1:5173/onboarding')
                    slug = 'browser-' + uuid.uuid4().hex[:10]
                    page.get_by_label('Workspace name').fill('Browser Test Consultancy')
                    page.get_by_label('Website address').fill(slug)
                    page.get_by_role('button', name='Create workspace', exact=True).click()
                    expect(page.get_by_role('link', name='Open website builder')).to_be_visible()
                    page.get_by_role('link', name='Open website builder').click()
                    expect(page.get_by_role('heading', name='Edit your saved draft')).to_be_visible()
                    page.get_by_label('Choose a layout').select_option('minimal-slate')
                    page.get_by_label('Website name', exact=True).fill('Browser Alpha')
                    page.get_by_role('button', name='Save draft', exact=True).click()
                    expect(page.get_by_text('Draft saved. This does not change the published website.')).to_be_visible()
                    page.reload()
                    expect(page.get_by_label('Website name', exact=True)).to_have_value('Browser Alpha')
                    expect(page.get_by_label('Choose a layout')).to_have_value('minimal-slate')
                    page.get_by_role('button', name='Publish website', exact=True).click()
                    expect(page.get_by_text('Website published from the saved draft.')).to_be_visible()
                    anonymous = browser.new_context()
                    public = anonymous.new_page()
                    public.goto(f'http://127.0.0.1:5173/sites/{slug}/')
                    expect(public.locator('.tenant-brand')).to_contain_text('Browser Alpha')
                    page.get_by_label('Website name', exact=True).fill('Browser Beta Draft')
                    page.get_by_role('button', name='Save draft', exact=True).click()
                    expect(page.get_by_text('Draft saved. This does not change the published website.')).to_be_visible()
                    public.reload()
                    expect(public.locator('.tenant-brand')).to_contain_text('Browser Alpha')
                    page.get_by_role('link', name='Open full preview', exact=True).click()
                    expect(page.get_by_role('heading', name='Private saved-draft preview')).to_be_visible()
                    expect(page.locator('.tenant-brand')).to_contain_text('Browser Beta Draft')
                    page.get_by_role('link', name='Return to website builder').click()
                    page.get_by_role('button', name='Publish saved draft', exact=True).click()
                    expect(page.get_by_text('Website published from the saved draft.')).to_be_visible()
                    public.reload()
                    expect(public.locator('.tenant-brand')).to_contain_text('Browser Beta Draft')
                    public.set_viewport_size({'width': 390, 'height': 844})
                    self.assertFalse(public.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
                    evidence = os.getenv('PLATFORM_EVIDENCE_DIR')
                    if evidence:
                        public.screenshot(path=str(Path(evidence) / 'public-website-mobile.png'), full_page=True)
                    page.on('dialog', lambda dialog: dialog.accept())
                    page.get_by_role('button', name='Unpublish website', exact=True).click()
                    expect(page.get_by_text('Website unpublished. The saved draft remains.')).to_be_visible()
                    public.reload()
                    expect(public.get_by_role('heading', name='This website is not available.')).to_be_visible()
                    response = anonymous.request.get(self.live_server_url + f'/sites/{slug}/')
                    self.assertEqual(response.status, 404)
                    self.assertEqual(errors, [])
                finally:
                    browser.close()
            tenant = Tenant.objects.get(slug=slug)
            site = Site.objects.get(tenant=tenant)
            self.assertFalse(site.is_published)
            self.assertEqual(site.content['brand']['name'], 'Browser Beta Draft')
            self.assertIsNone(site.published_content)
        finally:
            server.terminate()
            server.wait(timeout=15)
            server.stdout.close()
