"""
Django settings for AlbertDavidPIMS project.

Configured with environment-based secrets via python-decouple.
Never commit real secret keys, passwords, or local .env files.
"""

import os
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from decouple import Csv, config
from django.core.exceptions import ImproperlyConfigured

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

IS_VERCEL = bool(os.environ.get("VERCEL"))


# Security settings
DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)

SECRET_KEY = config("DJANGO_SECRET_KEY", default="")
if not SECRET_KEY:
    if DEBUG:
        # Ephemeral fallback only when running with DEBUG=True and no .env file.
        from django.core.management.utils import get_random_secret_key

        SECRET_KEY = get_random_secret_key()
    else:
        raise ImproperlyConfigured(
            "DJANGO_SECRET_KEY environment variable must be set when DJANGO_DEBUG is False."
        )

ALLOWED_HOSTS = config(
    "DJANGO_ALLOWED_HOSTS",
    default="127.0.0.1,localhost,.vercel.app",
    cast=Csv(),
)

CSRF_TRUSTED_ORIGINS = config(
    "DJANGO_CSRF_TRUSTED_ORIGINS",
    default="https://*.vercel.app",
    cast=Csv(),
)

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")


# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Local project apps
    "core.apps.CoreConfig",
    "products.apps.ProductsConfig",
    "services.apps.ServicesConfig",
    "enquiries.apps.EnquiriesConfig",
    "distributors.apps.DistributorsConfig",
    "customers.apps.CustomersConfig",
    "administration.apps.AdministrationConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "AlbertDavidPIMS.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
                "django.template.context_processors.media",
            ],
        },
    },
]

WSGI_APPLICATION = "AlbertDavidPIMS.wsgi.application"


# Database
# Uses PostgreSQL when DATABASE_URL is provided (recommended for Vercel).
# Falls back to /tmp/db.sqlite3 (ephemeral) on Vercel or local db.sqlite3 otherwise.
DATABASE_URL = config("DATABASE_URL", default="").strip()
if DATABASE_URL:
    parsed_db = urlparse(DATABASE_URL)
    if parsed_db.scheme not in ("postgres", "postgresql"):
        raise ImproperlyConfigured(
            "Unsupported DATABASE_URL scheme. Use postgres:// or postgresql://."
        )
    query_params = parse_qs(parsed_db.query)
    db_options = {}
    if "sslmode" in query_params and query_params["sslmode"]:
        db_options["sslmode"] = query_params["sslmode"][0]
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": parsed_db.path.lstrip("/"),
            "USER": parsed_db.username or "",
            "PASSWORD": parsed_db.password or "",
            "HOST": parsed_db.hostname or "",
            "PORT": str(parsed_db.port or 5432),
            "CONN_MAX_AGE": 60,
            "OPTIONS": db_options,
        }
    }
elif IS_VERCEL:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": Path("/tmp/db.sqlite3"),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }


# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]


# Internationalization
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True


# Static files (CSS, JavaScript, Images) served via WhiteNoise on serverless/production
STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"
WHITENOISE_USE_FINDERS = True

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedStaticFilesStorage",
    },
}

# Media files (uploaded product, service, and activity images)
MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"


# Authentication redirects
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "customers:portal"
LOGOUT_REDIRECT_URL = "core:home"


# Default primary key field type
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Custom Django Admin branding
ADMIN_SITE_HEADER = "Albert David PIMS Administration"
ADMIN_SITE_TITLE = "Albert David Admin"
ADMIN_INDEX_TITLE = "Pharmaceutical Information & Management Console"
