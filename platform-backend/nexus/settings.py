import os
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv


load_dotenv()
BASE_DIR = Path(__file__).resolve().parent.parent


def flag(name, default=False):
    return os.getenv(name, str(default)).strip().lower() in {'1', 'true', 'yes'}


def origin(name, default=''):
    value = os.getenv(name, default).strip().rstrip('/')
    if not value:
        return ''
    url = urlsplit(value)
    if (url.scheme not in {'http', 'https'} or not url.hostname or url.username or url.password
            or url.path or url.query or url.fragment):
        raise ValueError(f'{name} must be a bare HTTP(S) origin')
    return value


SECRET_KEY = os.getenv('SECRET_KEY', '').strip()
DEBUG = flag('DEBUG')
TESTING = 'test' in os.sys.argv or 'makemigrations' in os.sys.argv or flag('PLATFORM_TESTING')
# Explicit test settings or an opt-in flag is required to relax security.
TEST_SERVER = TESTING and (DEBUG or flag('PLATFORM_TESTING'))
if not SECRET_KEY:
    if not (DEBUG or TESTING):
        raise RuntimeError('Set SECRET_KEY in the server environment')
    SECRET_KEY = 'local-prototype-not-for-shared-use'
if not TESTING and not DEBUG and len(SECRET_KEY) < 32:
    raise RuntimeError('Shared environments require a long server-generated SECRET_KEY')
ALLOWED_HOSTS = [v.strip() for v in os.getenv('ALLOWED_HOSTS', 'localhost,127.0.0.1').split(',') if v.strip()]
if TEST_SERVER:
    ALLOWED_HOSTS = ['testserver']

ROOT_URLCONF = 'nexus.urls'
INSTALLED_APPS = [
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'rest_framework',
    'accounts',
    'tenants',
    'sites',
]
MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'nexus.middleware.RequestIdMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
]
WSGI_APPLICATION = 'nexus.wsgi.application'
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = False
USE_TZ = True

DATABASE_URL = os.getenv('DATABASE_URL', '').strip()
if not TESTING and not DATABASE_URL:
    raise RuntimeError('Set DATABASE_URL in the server environment')
if not DATABASE_URL or (TESTING and not flag('PLATFORM_USE_ENV_DATABASE')):
    DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'local.sqlite3'}}
elif DATABASE_URL.startswith(('postgres://', 'postgresql://')):
    import dj_database_url
    DATABASES = {'default': dj_database_url.config(default=DATABASE_URL, conn_max_age=0, ssl_require=True)}
elif DATABASE_URL.startswith('sqlite:///'):
    # Server-supplied local database path only; never a request-controlled value.
    path = DATABASE_URL[10:]
    if not path or not Path(path).is_absolute():
        raise RuntimeError('Use an absolute path for a server-configured SQLite file')
    DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': path}}
else:
    raise RuntimeError('DATABASE_URL must identify PostgreSQL or a server-configured SQLite file')

PASSWORD_HASHERS = ['django.contrib.auth.hashers.PBKDF2PasswordHasher']
AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'
SESSION_COOKIE_DOMAIN = None
SESSION_COOKIE_SECURE = not DEBUG and not TESTING
SESSION_COOKIE_NAME = 'urminexus_session'
SESSION_ENGINE = 'django.contrib.sessions.backends.db'
SESSION_COOKIE_AGE = 60 * 60 * 12
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_REFERRER_POLICY = 'same-origin'
SECURE_SSL_REDIRECT = flag('SECURE_SSL_REDIRECT', not DEBUG and not TESTING)
# Browsers ignore a Secure cookie on plain HTTP localhost. The explicit test settings
# select non-Secure loopback cookies without changing the production defaults here.
CSRF_COOKIE_SECURE = not DEBUG and not TESTING
CSRF_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_NAME = 'urminexus_csrf'
CSRF_HEADER_NAME = 'HTTP_X_CSRFTOKEN'
CSRF_TRUSTED_ORIGINS = []
PLATFORM_FRONTEND_URL = origin('PLATFORM_FRONTEND_URL', 'http://localhost:3000')
# Public sign-in/register endpoints issue a CSRF cookie, not an authenticated session.
# Trust only the server-configured origin for unsafe requests; no wildcard origins.
CSRF_TRUSTED_ORIGINS.extend([PLATFORM_FRONTEND_URL, origin('PLATFORM_LOCAL_URL', 'http://127.0.0.1:5173')])
CSRF_TRUSTED_ORIGINS = list(dict.fromkeys(filter(None, CSRF_TRUSTED_ORIGINS)))

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': ['rest_framework.authentication.SessionAuthentication'],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.IsAuthenticated'],
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'EXCEPTION_HANDLER': 'nexus.errors.api_exception_handler',
    'DEFAULT_THROTTLE_RATES': {'signup': '5/minute', 'signin': '12/minute', 'recovery': '6/minute', 'reissue': '3/5minutes', 'recovery_request': '6/minute'},
    'TEST_REQUEST_DEFAULT_FORMAT': 'json',
}
# Local tests explicitly select nexus.test_settings; do not lower limits just
# because an unrelated management command happens to contain the substring 'test'.
if TEST_SERVER:
    REST_FRAMEWORK['DEFAULT_THROTTLE_RATES'] = {key: '1000/minute' for key in REST_FRAMEWORK['DEFAULT_THROTTLE_RATES']}
# Used for local manual checks only, when explicitly enabled with Django's dev server.
if DEBUG and flag('PLATFORM_ALLOW_LOCAL_CLIENT', TESTING):
    REST_FRAMEWORK['DEFAULT_AUTHENTICATION_CLASSES'].append('accounts.authentication.LocalSessionAuthentication')
AUTHENTICATION_BACKENDS = ['accounts.authentication.PlatformBackend']
SESSION_SERIALIZER = 'django.contrib.sessions.serializers.JSONSerializer'
TOKEN_MAX_AGE = 60 * 60
SITE_SLUG_DOMAIN = 'sites.urminexus.example'
SITE_PUBLIC_ENABLED = flag('SITE_PUBLIC_ENABLED', False)
PLATFORM_USE_HTTPS_DATABASE = flag('PLATFORM_USE_HTTPS_DATABASE', not DEBUG and not TESTING)
if TESTING and flag('PLATFORM_USE_ENV_DATABASE', False) and DATABASE_URL.startswith(('postgres://', 'postgresql://')):
    import dj_database_url
    DATABASES = {'default': dj_database_url.config(default=DATABASE_URL, conn_max_age=0, ssl_require=PLATFORM_USE_HTTPS_DATABASE)}
    # Django prefixes the database under test. Require an explicitly isolated local/test URL.
    if not DATABASES['default']['NAME'].startswith('test_') or DATABASES['default']['HOST'] not in {'127.0.0.1', 'localhost', '::1'}:
        raise RuntimeError('Tests must target a separate loopback test_ database')
SITE_DRAFT_MAX_BYTES = 16_000
SITE_DRAFT_MAX_CHANGES = 100
TIME_ZONES = [
    'UTC', 'Asia/Kolkata', 'Asia/Kathmandu', 'Asia/Dhaka', 'Asia/Dubai',
    'Asia/Singapore', 'Australia/Sydney', 'Europe/London', 'America/Toronto',
]
# Outbound mail is deliberately not wired. Even an environment override cannot enable it.
MAIL_ENABLED = False
LOGGING = {
    'version': 1, 'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': 'WARNING'},
    'loggers': {'nexus': {'handlers': ['console'], 'level': 'INFO', 'propagate': False}},
}
