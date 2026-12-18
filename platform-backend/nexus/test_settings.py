"""Explicit local test settings. Never use for a server or shared environment.

Select with DJANGO_SETTINGS_MODULE=nexus.test_settings and run via manage.py test.
Production keeps its Secure-cookie and TLS policy in nexus.settings.
"""
import os
# Keep the test environment self-contained even when a developer's shell is shared.
# This never selects the production settings or disables their required configuration.
os.environ.setdefault('PLATFORM_TESTING', '1')
os.environ.setdefault('SECRET_KEY', 'local-test-only-not-for-shared-use')

from .settings import *  # noqa: E402,F401,F403


DEBUG = True
TESTING = True
# This module always uses its local secret; never inherit a supplied one.
SECRET_KEY = 'local-test-only-not-for-shared-use'
os.environ['SECRET_KEY'] = SECRET_KEY
ALLOWED_HOSTS = ['testserver']
# Real servers keep Secure cookies and HTTPS. These plain-HTTP test clients need a
# cookie jar that matches a loopback development browser; production is not overridden.
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
SECURE_SSL_REDIRECT = False
CSRF_TRUSTED_ORIGINS = ['http://testserver', 'http://localhost:5173', 'http://127.0.0.1:5173']
# Local-only token handoff for exercising account flows; no sender is installed.
MAIL_ENABLED = False
