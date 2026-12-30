"""
WSGI config for AlbertDavidPIMS project.

It exposes the WSGI callable as a module-level variable named ``application``,
plus ``app`` for Vercel's Python serverless runtime.
"""

import os
from pathlib import Path

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "AlbertDavidPIMS.settings")

application = get_wsgi_application()

# Preview-only bootstrap when running on Vercel without an external DATABASE_URL.
# For persistent production data, configure DATABASE_URL (e.g. Neon/Supabase Postgres).
if os.environ.get("VERCEL") and not os.environ.get("DATABASE_URL"):
    tmp_db = Path("/tmp/db.sqlite3")
    if not tmp_db.exists():
        from django.core.management import call_command

        call_command("migrate", interactive=False, verbosity=0)
        call_command("seed_data", verbosity=0)

app = application
