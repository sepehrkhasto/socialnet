from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from .models import User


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

    return user
