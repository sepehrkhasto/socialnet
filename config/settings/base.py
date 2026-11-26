"""
Base settings shared by every environment.

Rules for this file:
- Nothing secret is written here. Secrets come from environment variables (.env in dev).
- Nothing environment-specific is written here. dev.py / prod.py override what they need.
"""

from datetime import timedelta
from pathlib import Path

from decouple import Csv, config
from django.templatetags.static import static
from django.urls import reverse_lazy

# config/settings/base.py -> parents[2] is the repository root (where manage.py lives)
BASE_DIR = Path(__file__).resolve().parents[2]


# ---------------------------------------------------------------------------
# Core
# ---------------------------------------------------------------------------
SECRET_KEY = config("DJANGO_SECRET_KEY")  # no default on purpose: fail loudly if missing
DEBUG = config("DJANGO_DEBUG", default=False, cast=bool)
ALLOWED_HOSTS = config("DJANGO_ALLOWED_HOSTS", default="", cast=Csv())

# The admin URL is configurable so production does not sit on the guessable /admin/.
ADMIN_URL = config("DJANGO_ADMIN_URL", default="admin/")


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
# The admin theme must come before django.contrib.admin: it replaces the
# admin's templates, and Django uses the first template it finds.
ADMIN_THEME_APPS = [
    "unfold",
]

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]

THIRD_PARTY_APPS = [
    "axes",  # login brute-force protection
]

LOCAL_APPS = [
    "apps.core",
    "apps.accounts",
    "apps.relationships",
    "apps.posts",
    "apps.moderation",
    "apps.matching",
]

INSTALLED_APPS = ADMIN_THEME_APPS + DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS


# ---------------------------------------------------------------------------
# Middleware (order matters — security first, then sessions, then auth)
# ---------------------------------------------------------------------------
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    # Must stay last: it turns a locked-out login into the "too many attempts" page.
    "axes.middleware.AxesMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------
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
            ],
        },
    },
]


# ---------------------------------------------------------------------------
# Database
# Phase 1: SQLite (DB_ENGINE=sqlite). End of phase 1: DB_ENGINE=postgres + fresh `migrate`.
# Production is ALWAYS PostgreSQL — prod.py refuses to start on SQLite.
# ---------------------------------------------------------------------------
DB_ENGINE = config("DB_ENGINE", default="sqlite")

if DB_ENGINE == "postgres":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": config("DB_NAME"),
            "USER": config("DB_USER"),
            "PASSWORD": config("DB_PASSWORD"),
            "HOST": config("DB_HOST", default="localhost"),
            "PORT": config("DB_PORT", default=5432, cast=int),
            # Reuse connections between requests instead of opening one per request.
            "CONN_MAX_AGE": config("DB_CONN_MAX_AGE", default=60, cast=int),
            "CONN_HEALTH_CHECKS": True,
        }
    }
elif DB_ENGINE == "sqlite":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": BASE_DIR / "db.sqlite3",
        }
    }
else:
    raise ValueError(f"Unknown DB_ENGINE={DB_ENGINE!r}; use 'sqlite' or 'postgres'.")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------
# MUST be set before the very first `migrate`. Changing it later is painful.
AUTH_USER_MODEL = "accounts.User"

# Login is by username only; email is used for password reset, never to log in.
# So Django's default backend is all we need.
AUTHENTICATION_BACKENDS = [
    # Checked first: refuses to even try the password while a login is locked out.
    "axes.backends.AxesStandaloneBackend",
    "django.contrib.auth.backends.ModelBackend",
]

# ---------------------------------------------------------------------------
# Login brute-force protection (django-axes). Attempts are stored in the
# database, so this works on SQLite with no Redis.
# ---------------------------------------------------------------------------
AXES_FAILURE_LIMIT = 5  # wrong passwords in a row...
AXES_COOLOFF_TIME = timedelta(minutes=15)  # ...lock that username from that IP for 15 minutes
# Username AND IP together: one attacker can't lock a real person out of their
# account from everywhere, and can't keep guessing from the same address.
AXES_LOCKOUT_PARAMETERS = [["username", "ip_address"]]
AXES_RESET_ON_SUCCESS = True  # a correct login clears the counter
AXES_LOCKOUT_TEMPLATE = "accounts/locked_out.html"

# Argon2id is the first hasher, so every new or changed password uses it.
# The others stay listed only so older hashes still verify; Django re-hashes
# them with Argon2id the next time that person logs in.
PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2SHA1PasswordHasher",
    "django.contrib.auth.hashers.ScryptPasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 10},
    },
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# These are URL *names* (namespace:name). They resolve once the apps' urls exist.
LOGIN_URL = "accounts:login"
LOGIN_REDIRECT_URL = "core:home"
LOGOUT_REDIRECT_URL = "core:home"  # logged out → the landing page


# ---------------------------------------------------------------------------
# Internationalization — store UTC, convert for display
# ---------------------------------------------------------------------------
LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True


# ---------------------------------------------------------------------------
# Static & media files
# ---------------------------------------------------------------------------
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"  # `collectstatic` target, never committed

MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"  # user uploads, never committed

STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
}


# ---------------------------------------------------------------------------
# Upload limits (Django-level; the web server gets its own limit in production)
# ---------------------------------------------------------------------------
DATA_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024  # whole request body, excluding files
FILE_UPLOAD_MAX_MEMORY_SIZE = 5 * 1024 * 1024  # above this, uploads stream to a temp file

# Project-specific limits, read by forms/validators so they live in ONE place.
SOCIAL = {
    "POST_IMAGE_MAX_BYTES": 5 * 1024 * 1024,
    "POST_MAX_IMAGES": 10,
    "AVATAR_MAX_BYTES": 2 * 1024 * 1024,
    "AVATAR_MAX_SIDE": 512,  # px; avatars show at 128px, so 512 stays sharp on 3x screens
    "AVATAR_MAX_PIXELS": 40_000_000,  # width × height; stops "decompression bomb" images
    "ALLOWED_IMAGE_FORMATS": ("JPEG", "PNG", "WEBP"),
    "CAPTION_MAX_LENGTH": 2200,
    "COMMENT_MAX_LENGTH": 1000,
    "FEED_PAGE_SIZE": 20,
}


# ---------------------------------------------------------------------------
# Logging — to stdout; the process manager / container collects it
# ---------------------------------------------------------------------------
LOG_LEVEL = config("DJANGO_LOG_LEVEL", default="INFO")

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{asctime} {levelname} {name} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
    },
    "root": {"handlers": ["console"], "level": LOG_LEVEL},
    "loggers": {
        "django": {"handlers": ["console"], "level": LOG_LEVEL, "propagate": False},
        "apps": {"handlers": ["console"], "level": LOG_LEVEL, "propagate": False},
    },
}

PASSWORD_RESET_TIMEOUT = 60 * 60  # one hour, in seconds


# ---------------------------------------------------------------------------
# Admin panel theme (django-unfold)
# Colours are halqe's own: "primary" is lapis, "base" is the blue-grey of the app.
# ---------------------------------------------------------------------------
UNFOLD = {
    "SITE_TITLE": "halqe admin",
    "SITE_HEADER": "halqe",
    "SITE_SUBHEADER": "Staff console",
    "SITE_URL": "/",
    "SITE_ICON": lambda request: static("img/icon-192.png"),
    "SITE_FAVICONS": [
        {
            "rel": "icon",
            "sizes": "192x192",
            "type": "image/png",
            "href": lambda request: static("img/icon-192.png"),
        },
    ],
    # A coloured badge in the header, so nobody mistakes production for dev.
    "ENVIRONMENT": "apps.core.admin_theme.environment_callback",
    "SHOW_HISTORY": True,
    "SHOW_VIEW_ON_SITE": True,
    "COLORS": {
        "base": {
            "50": "oklch(98.5% .003 278)",
            "100": "oklch(97.1% .007 278)",
            "200": "oklch(93% .01 278)",
            "300": "oklch(87% .015 278)",
            "400": "oklch(71% .03 278)",
            "500": "oklch(55% .04 278)",
            "600": "oklch(49% .043 278)",
            "700": "oklch(37% .045 280)",
            "800": "oklch(27% .045 282)",
            "900": "oklch(23.6% .045 284)",
            "950": "oklch(18.7% .044 281)",
        },
        "primary": {
            "50": "oklch(97% .02 272)",
            "100": "oklch(94% .04 272)",
            "200": "oklch(88% .07 272)",
            "300": "oklch(80% .11 273)",
            "400": "oklch(68% .16 272)",
            "500": "oklch(55.2% .221 272)",
            "600": "oklch(48% .21 270)",
            "700": "oklch(42.8% .194 270)",
            "800": "oklch(37% .16 270)",
            "900": "oklch(31% .13 270)",
            "950": "oklch(23% .09 270)",
        },
    },
    "SIDEBAR": {
        "show_search": True,
        "show_all_applications": True,
        "navigation": [
            {
                "title": "People",
                "separator": True,
                "items": [
                    {
                        "title": "Users",
                        "icon": "person",
                        "link": reverse_lazy("admin:accounts_user_changelist"),
                    },
                    {
                        "title": "Profiles",
                        "icon": "badge",
                        "link": reverse_lazy("admin:accounts_profile_changelist"),
                    },
                    {
                        "title": "Groups",
                        "icon": "groups",
                        "link": reverse_lazy("admin:auth_group_changelist"),
                    },
                ],
            },
            {
                "title": "Relationships",
                "separator": True,
                "items": [
                    {
                        "title": "Follows",
                        "icon": "person_add",
                        "link": reverse_lazy("admin:relationships_follow_changelist"),
                    },
                    {
                        "title": "Follow requests",
                        "icon": "pending",
                        "link": reverse_lazy("admin:relationships_followrequest_changelist"),
                    },
                    {
                        "title": "Blocks",
                        "icon": "block",
                        "link": reverse_lazy("admin:relationships_block_changelist"),
                    },
                ],
            },
            {
                "title": "Security",
                "separator": True,
                "items": [
                    {
                        "title": "Failed logins",
                        "icon": "lock",
                        "link": reverse_lazy("admin:axes_accessattempt_changelist"),
                    },
                    {
                        "title": "Login history",
                        "icon": "history",
                        "link": reverse_lazy("admin:axes_accesslog_changelist"),
                    },
                ],
            },
        ],
    },
}
