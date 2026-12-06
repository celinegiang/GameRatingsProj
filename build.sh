#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
python manage.py seed_games
if [ -n "$RAWG_API_KEY" ]; then python manage.py import_games --count 40; fi
if [ -n "$DJANGO_SUPERUSER_USERNAME" ]; then python manage.py createsuperuser --no-input || true; fi