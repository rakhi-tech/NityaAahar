import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured


# --------------------------------------------------
# BASE DIRECTORY
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
# --------------------------------------------------
# LOAD ENVIRONMENT VARIABLES FROM .env
# --------------------------------------------------

ENV_FILE = BASE_DIR / ".env"

if ENV_FILE.exists():
    with open(ENV_FILE, "r", encoding="utf-8-sig") as env_file:
        for line in env_file:
            line = line.strip()

            # Ignore blank lines and comments.
            if not line or line.startswith("#"):
                continue

            # Read KEY=VALUE settings.
            if "=" in line:
                key, value = line.split("=", 1)

                key = key.strip()
                value = value.strip().strip('"').strip("'")

                if key:
                    os.environ.setdefault(key, value)

# --------------------------------------------------
# SECURITY SETTINGS
# --------------------------------------------------

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY")

if not SECRET_KEY:
    raise ImproperlyConfigured(
        "DJANGO_SECRET_KEY environment variable is missing."
    )


DEBUG = os.environ.get("DJANGO_DEBUG", "True").lower() == "true"


ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ.get(
        "ALLOWED_HOSTS", "127.0.0.1,localhost"
    ).split(",")
    if host.strip()
]


# --------------------------------------------------
# APPLICATIONS
# --------------------------------------------------

INSTALLED_APPS = [
    "django.contrib.messages",
    "django.contrib.staticfiles",

    "core",
    "user_portal",
    "adminpanel",
]


# --------------------------------------------------
# MIDDLEWARE
# --------------------------------------------------

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",

    "django.contrib.sessions.middleware.SessionMiddleware",

    "django.middleware.common.CommonMiddleware",

    "django.middleware.csrf.CsrfViewMiddleware",

    "django.contrib.messages.middleware.MessageMiddleware",

    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]


# --------------------------------------------------
# URL CONFIGURATION
# --------------------------------------------------

ROOT_URLCONF = "config.urls"


# --------------------------------------------------
# TEMPLATES
# --------------------------------------------------

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",

        "DIRS": [BASE_DIR / "templates"],

        "APP_DIRS": True,

        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",

                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]


# --------------------------------------------------
# WSGI
# --------------------------------------------------

WSGI_APPLICATION = "config.wsgi.application"


# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

# Django ORM database operations are intentionally disabled.
# All application data will use MongoDB through PyMongo.

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.dummy",
    }
}


# --------------------------------------------------
# MONGODB CONFIGURATION
# --------------------------------------------------

MONGODB_URI = os.environ.get("MONGODB_URI")

MONGODB_DATABASE = os.environ.get("MONGODB_DATABASE")


# --------------------------------------------------
# SESSION CONFIGURATION
# --------------------------------------------------

# Temporary signed-cookie session backend.
# MongoDB-backed authentication will be implemented separately.

SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"

SESSION_COOKIE_NAME = "nityaahar_session"

SESSION_COOKIE_HTTPONLY = True

SESSION_COOKIE_SAMESITE = "Lax"

SESSION_COOKIE_SECURE = not DEBUG

SESSION_COOKIE_AGE = 3600


# --------------------------------------------------
# MESSAGE STORAGE
# --------------------------------------------------

MESSAGE_STORAGE = (
    "django.contrib.messages.storage.cookie.CookieStorage"
)


# --------------------------------------------------
# PASSWORD CONFIGURATION
# --------------------------------------------------

# We will use Django password hashers directly:
# make_password()
# check_password()

# Do not use Django's default relational authentication system.

AUTH_PASSWORD_VALIDATORS = []


# --------------------------------------------------
# CSRF SECURITY
# --------------------------------------------------

CSRF_COOKIE_SAMESITE = "Lax"

CSRF_COOKIE_SECURE = not DEBUG


# --------------------------------------------------
# INTERNATIONALIZATION
# --------------------------------------------------

LANGUAGE_CODE = "en-us"

TIME_ZONE = "Asia/Kolkata"

USE_I18N = True

USE_TZ = True


# --------------------------------------------------
# STATIC FILES
# --------------------------------------------------

STATIC_URL = "static/"

STATICFILES_DIRS = [
    BASE_DIR / "static",
]


# --------------------------------------------------
# DEFAULT PRIMARY KEY
# --------------------------------------------------

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
