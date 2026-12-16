from django.core.cache import caches
from django.core.management import call_command
from django.test import TestCase, override_settings


class DatabaseCacheInfrastructureTests(TestCase):
    def test_database_cache_table_can_be_created_and_used(self):
        cache_config = {
            "default": {
                "BACKEND": "django.core.cache.backends.db.DatabaseCache",
                "LOCATION": "django_cache_test",
                "TIMEOUT": 60,
            }
        }
        with override_settings(CACHES=cache_config):
            call_command("createcachetable", "django_cache_test", verbosity=0)
            cache = caches["default"]
            cache.set("infrastructure-probe", "shared-cache-ok", timeout=30)
            self.assertEqual(cache.get("infrastructure-probe"), "shared-cache-ok")
