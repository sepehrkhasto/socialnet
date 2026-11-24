from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator

RESERVED_USERNAMES = frozenset(
    {
        "admin",
        "root",
        "support",
        "help",
        "login",
        "logout",
        "signup",
        "register",
        "accounts",
        "api",
        "settings",
        "static",
        "media",
        "explore",
        "search",
        "match",
        "reports",
        "null",
        "undefined",
    }
)

username_validator = RegexValidator(
    regex=r"^[a-z0-9._]{3,30}$",
    message=(
        "Username must be 3-30 characters: lowercase letters, digits, dots or underscores only."
    ),
    code="invalid_username",
)


def validate_username_not_reserved(value):
    if value.strip().lower() in RESERVED_USERNAMES:
        raise ValidationError("This username is not available", code="reserved_username")
