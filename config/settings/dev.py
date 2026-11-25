"""Local development settings. Never used on a server."""

from .base import *  # noqa: F403
from .base import INSTALLED_APPS, MIDDLEWARE

DEBUG = True
ALLOWED_HOSTS = ["localhost", "127.0.0.1"]

# Emails (password reset, etc.) are printed to the terminal instead of being sent.
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

# --- Django Debug Toolbar: shows every SQL query per page → catches N+1 early ---
INSTALLED_APPS = [*INSTALLED_APPS, "debug_toolbar"]
MIDDLEWARE = ["debug_toolbar.middleware.DebugToolbarMiddleware", *MIDDLEWARE]
INTERNAL_IPS = ["127.0.0.1"]
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
