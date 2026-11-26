import logging

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from .models import User

logger = logging.getLogger(__name__)


@transaction.atomic
def register_user(*, username, email, password):
    try:
        with transaction.atomic():
            user = User.objects.create_user(username=username, email=email, password=password)
    except IntegrityError as err:
        if User.objects.filter(username=username.strip().lower()).exists():
            raise ValidationError({"username": "This username is not available"}) from err
        if User.objects.filter(email=email.strip().lower()).exists():
            raise ValidationError({"email": "An account with this email already exists"}) from err
        raise

    logger.info("User registered: id=%s", user.id)
    return user


def update_profile(*, profile, bio):
    profile.bio = bio
    profile.save(update_fields=["bio", "updated_at"])
    return profile
