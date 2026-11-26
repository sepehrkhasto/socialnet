from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator, RegexValidator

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
        "staff",
        "official",
        "moderator",
        "halqe",
        "system",
    }
)

username_validator = RegexValidator(
    regex=r"^(?!\.)(?!.*\.\.)[a-z0-9._]{3,30}(?<!\.)\Z",
    message=(
        "Username must be 3-30 characters: lowercase letters, digits, dots or underscores. "
        "A dot can't come first, last, or next to another dot."
    ),
    code="invalid_username",
)

avatar_extension_validator = FileExtensionValidator(
    allowed_extensions=["jpg", "jpeg", "png", "webp"]
)


def validate_username_not_reserved(value):
    if value.strip().lower() in RESERVED_USERNAMES:
        raise ValidationError("This username is not available", code="reserved_username")


def validator_avatar_size(file):
    limit = settings.SOCIAL["AVATAR_MAX_BYTES"]
    limit_mb = limit // (1024 * 1024)
    if file.size > limit:
        raise ValidationError(
            f"Avatar must be at most {limit_mb} MB.",
            code="avatar_too_large",
        )
