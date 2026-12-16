#!/usr/bin/env bash
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
# Ensure Django's shared database-backed cache exists when Redis is not configured.
if [ -z "${REDIS_URL:-}" ] && [ "${DEBUG:-False}" != "True" ]; then
    python manage.py createcachetable --dry-run django_cache >/dev/null 2>&1 || true
    python manage.py createcachetable django_cache
fi



