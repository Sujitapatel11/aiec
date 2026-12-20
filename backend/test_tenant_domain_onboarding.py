import os
from unittest.mock import patch

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'aiec.settings')

import django
django.setup()

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from api.models import Consultancy, ConsultancyDomain, ConsultancyMembership, ConsultancyWebsite


class ConsultancyDomainModelTests(TestCase):
    def setUp(self):
        self.tenant = Consultancy.objects.create(name='Tenant A', slug='tenant-a')

    def test_domain_is_normalized_and_hostname_only(self):
        domain = ConsultancyDomain(
            consultancy=self.tenant, domain=' WWW.Example.COM. ',
            verification_token='a' * 48,
        )
        domain.save()
        self.assertEqual(domain.domain, 'www.example.com')

    def test_domain_rejects_scheme_path_port_and_wildcard(self):
        for value in ('https://example.com', 'example.com/path', 'example.com:443', '*.example.com', 'localhost'):
            with self.subTest(value=value):
                domain = ConsultancyDomain(
                    consultancy=self.tenant, domain=value,
                    verification_token=(str(abs(hash(value))) * 8)[:48],
                )
                with self.assertRaises(ValidationError):
                    domain.full_clean()

    def test_only_one_primary_domain_per_tenant(self):
        first = ConsultancyDomain.objects.create(
            consultancy=self.tenant, domain='one.example.com',
            verification_token='1' * 48, is_verified=True, is_primary=True,
        )
        second = ConsultancyDomain(
            consultancy=self.tenant, domain='two.example.com',
            verification_token='2' * 48, is_verified=True, is_primary=True,
        )
        with self.assertRaises(ValidationError):
            second.save()
        self.assertTrue(first.is_primary)

    def test_website_rejects_invalid_colors_and_non_object_content(self):
        website = ConsultancyWebsite(
            consultancy=self.tenant, primary_color='red', content=['not', 'an', 'object']
        )
        with self.assertRaises(ValidationError):
            website.full_clean()


class ConsultancyOnboardingApiTests(TestCase):
    def setUp(self):
        self.tenant = Consultancy.objects.create(name='Tenant A', slug='tenant-a')
        self.owner = User.objects.create_user(username='tenant_owner', password='StrongPass123!')
        self.staff = User.objects.create_user(username='tenant_staff', password='StrongPass123!')
        ConsultancyMembership.objects.create(consultancy=self.tenant, user=self.owner, role='owner')
        ConsultancyMembership.objects.create(consultancy=self.tenant, user=self.staff, role='staff')
        self.client = APIClient()

    def test_provisioning_is_not_public_and_requires_platform_superuser(self):
        response = self.client.post('/api/platform/consultancies/', {
            'name': 'Tenant B', 'owner_username': 'owner_b',
            'owner_email': 'owner_b@example.test', 'owner_password': 'VeryStrongPassword123!'
        }, format='json')
        self.assertIn(response.status_code, (401, 403))
        self.client.force_authenticate(user=self.owner)
        denied = self.client.post('/api/platform/consultancies/', {
            'name': 'Tenant B', 'owner_username': 'owner_b',
            'owner_email': 'owner_b@example.test', 'owner_password': 'VeryStrongPassword123!'
        }, format='json')
        self.assertEqual(denied.status_code, 403)

    def test_platform_superuser_provisions_tenant_owner_and_website_atomically(self):
        platform = User.objects.create_superuser(
            username='platform_root', email='root@example.test', password='VeryStrongPassword123!'
        )
        self.client.force_authenticate(user=platform)
        response = self.client.post('/api/platform/consultancies/', {
            'name': 'Tenant B', 'slug': 'tenant-b',
            'owner_username': 'owner_b', 'owner_email': 'owner_b@example.test',
            'owner_password': 'VeryStrongPassword123!'
        }, format='json')
        self.assertEqual(response.status_code, 201)
        tenant = Consultancy.objects.get(slug='tenant-b')
        self.assertTrue(ConsultancyMembership.objects.filter(
            consultancy=tenant, user__username='owner_b', role='owner'
        ).exists())
        self.assertTrue(ConsultancyWebsite.objects.filter(consultancy=tenant).exists())

    def test_staff_cannot_manage_domain_or_website(self):
        self.client.force_authenticate(user=self.staff)
        self.assertEqual(self.client.post('/api/tenancy/domains/', {
            'domain': 'tenant.example.com'
        }, format='json').status_code, 403)
        self.assertEqual(self.client.get('/api/tenancy/website/').status_code, 403)

    def test_domain_verification_and_primary_domain_selection(self):
        self.client.force_authenticate(user=self.owner)
        created = self.client.post('/api/tenancy/domains/', {
            'domain': 'tenant.example.com'
        }, format='json')
        self.assertEqual(created.status_code, 201)
        domain_id = created.data['id']
        token = created.data['dns_txt_record']['value']
        class Record:
            strings = [token.encode()]
        with patch('dns.resolver.resolve', return_value=[Record()]):
            verified = self.client.post(f'/api/tenancy/domains/{domain_id}/verify/')
        self.assertEqual(verified.status_code, 200)
        primary = self.client.post(f'/api/tenancy/domains/{domain_id}/primary/')
        self.assertEqual(primary.status_code, 200)
        self.assertTrue(ConsultancyDomain.objects.get(pk=domain_id).is_primary)

    def test_public_site_requires_verified_primary_host_and_published_content(self):
        domain = ConsultancyDomain.objects.create(
            consultancy=self.tenant, domain='tenant.example.com',
            verification_token='z' * 48, is_verified=True, is_primary=True,
        )
        website = ConsultancyWebsite.objects.create(
            consultancy=self.tenant, tagline='Tenant A', is_published=True
        )
        with override_settings(ALLOWED_HOSTS=['testserver', 'tenant.example.com']):
            response = self.client.get(
                '/api/public/consultancy-website/',
                HTTP_HOST='tenant.example.com',
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['consultancy']['slug'], self.tenant.slug)

    def test_public_slug_serves_only_published_tenant_website(self):
        website = ConsultancyWebsite.objects.create(
            consultancy=self.tenant, tagline='Tenant A', is_published=True
        )
        response = self.client.get('/api/public/consultancy-website/?slug=tenant-a')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['consultancy']['slug'], self.tenant.slug)
        self.assertEqual(response.data['website']['tagline'], website.tagline)

    def test_public_slug_does_not_expose_unpublished_or_other_tenant_website(self):
        ConsultancyWebsite.objects.create(consultancy=self.tenant, is_published=False)
        unpublished = self.client.get('/api/public/consultancy-website/?slug=tenant-a')
        self.assertEqual(unpublished.status_code, 404)
        other = Consultancy.objects.create(name='Tenant B', slug='tenant-b')
        ConsultancyWebsite.objects.create(consultancy=other, is_published=True)
        response = self.client.get('/api/public/consultancy-website/?slug=tenant-b')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['consultancy']['slug'], 'tenant-b')

    def test_public_host_cannot_select_another_tenant_by_query_parameter(self):
        ConsultancyWebsite.objects.create(consultancy=self.tenant, is_published=True)
        response = self.client.get(
            '/api/public/consultancy-website/?domain=tenant.example.com',
            HTTP_HOST='testserver',
        )
        self.assertEqual(response.status_code, 404)


class VerifiedTenantOriginMiddlewareTests(TestCase):
    def setUp(self):
        self.tenant = Consultancy.objects.create(name='Tenant A', slug='tenant-a')
        self.client = APIClient()

    def test_cors_allows_only_exact_verified_tenant_origin(self):
        from django.http import HttpResponse
        from django.test import RequestFactory
        from api.tenant_cors_middleware import VerifiedTenantCorsMiddleware

        factory = RequestFactory()
        request = factory.options('/api/public/consultancy-website/', HTTP_ORIGIN='https://tenant.example.com')
        response = HttpResponse()
        with patch('api.models.ConsultancyDomain.objects.filter') as query:
            query.return_value.exists.return_value = True
            result = VerifiedTenantCorsMiddleware(lambda req: response).process_response(request, response)
        self.assertEqual(result['Access-Control-Allow-Origin'], 'https://tenant.example.com')
        self.assertNotIn('Access-Control-Allow-Credentials', result)

    def test_cors_rejects_untrusted_origin_and_nonstandard_port(self):
        from django.http import HttpResponse
        from django.test import RequestFactory
        from api.tenant_cors_middleware import VerifiedTenantCorsMiddleware

        factory = RequestFactory()
        middleware = VerifiedTenantCorsMiddleware(lambda req: HttpResponse())
        for origin in ('https://evil.example.com', 'https://tenant.example.com:8443', 'javascript://tenant.example.com'):
            with self.subTest(origin=origin):
                request = factory.get('/', HTTP_ORIGIN=origin)
                response = middleware.process_response(request, HttpResponse())
                self.assertNotIn('Access-Control-Allow-Origin', response)

    def test_csrf_trusts_only_verified_https_tenant_origin(self):
        from django.test import RequestFactory
        from api.tenant_csrf_middleware import VerifiedTenantCsrfViewMiddleware

        factory = RequestFactory()
        middleware = VerifiedTenantCsrfViewMiddleware(lambda req: None)
        request = factory.post('/', secure=True, HTTP_ORIGIN='https://tenant.example.com')
        with patch('api.models.ConsultancyDomain.objects.filter') as query:
            query.return_value.exists.return_value = True
            self.assertTrue(middleware._origin_verified(request))

    def test_csrf_rejects_untrusted_and_http_tenant_origin(self):
        from django.test import RequestFactory
        from api.tenant_csrf_middleware import VerifiedTenantCsrfViewMiddleware

        factory = RequestFactory()
        middleware = VerifiedTenantCsrfViewMiddleware(lambda req: None)
        for origin in ('https://evil.example.com', 'http://tenant.example.com', 'https://tenant.example.com:8443'):
            with self.subTest(origin=origin):
                request = factory.post('/', secure=True, HTTP_ORIGIN=origin)
                with patch('api.models.ConsultancyDomain.objects.filter') as query:
                    query.return_value.exists.return_value = False
                    self.assertFalse(middleware._origin_verified(request))


    def test_cors_preflight_returns_204_for_verified_tenant_origin(self):
        from api.tenant_cors_middleware import VerifiedTenantCorsMiddleware
        from django.test import RequestFactory

        request = RequestFactory().options(
            '/api/tenancy/website/',
            HTTP_ORIGIN='https://tenant.example.com',
            HTTP_ACCESS_CONTROL_REQUEST_METHOD='PATCH',
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS='authorization,content-type',
        )
        with patch('api.models.ConsultancyDomain.objects.filter') as query:
            query.return_value.exists.return_value = True
            response = VerifiedTenantCorsMiddleware(lambda req: None).process_request(request)
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response['Access-Control-Allow-Origin'], 'https://tenant.example.com')
        self.assertIn('Origin', response['Vary'])


    def test_public_testimonials_are_scoped_to_requested_tenant(self):
        from api.models import VideoTestimonial
        tenant_b = Consultancy.objects.create(name='Tenant B', slug='tenant-b')
        VideoTestimonial.objects.create(
            consultancy=self.tenant,
            student_name='Tenant A student',
            video_url='https://cdn.example.test/a.mp4',
            is_published=True,
        )
        VideoTestimonial.objects.create(
            consultancy=tenant_b,
            student_name='Tenant B student',
            video_url='https://cdn.example.test/b.mp4',
            is_published=True,
        )
        response_a = self.client.get(
            '/api/testimonials/video/public/',
            HTTP_X_CONSULTANCY_SLUG='tenant-a',
        )
        response_b = self.client.get(
            '/api/testimonials/video/public/',
            HTTP_X_CONSULTANCY_SLUG='tenant-b',
        )
        self.assertEqual(response_a.status_code, 200)
        self.assertEqual(response_b.status_code, 200)
        self.assertEqual([row['student_name'] for row in response_a.data], ['Tenant A student'])
        self.assertEqual([row['student_name'] for row in response_b.data], ['Tenant B student'])

    def test_public_testimonials_reject_unknown_tenant(self):
        response = self.client.get(
            '/api/testimonials/video/public/',
            HTTP_X_CONSULTANCY_SLUG='unknown-tenant',
        )
        self.assertEqual(response.status_code, 404)
