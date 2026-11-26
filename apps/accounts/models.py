from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.db.models.functions import Lower
from django.templatetags.static import static

from apps.core.models import TimeStampedModel
from apps.core.utils import avatar_upload_to

from .managers import UserManager
from .validators import (
    avatar_extension_validator,
    username_validator,
    validate_username_not_reserved,
    validator_avatar_size,
)


class User(AbstractBaseUser, PermissionsMixin, TimeStampedModel):
    username = models.CharField(
        max_length=30,
        unique=True,
        validators=[username_validator, validate_username_not_reserved],
        error_messages={"unique": "This username is not available"},
    )
    email = models.EmailField(
        unique=True,
        error_messages={"unique": "An account with this email already exists"},
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    deletion_requested_at = models.DateTimeField(null=True, blank=True, db_index=True)
    objects = UserManager()

    USERNAME_FIELD = "username"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["email"]

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(username=Lower("username")),
                name="user_username_lowercase",
            ),
            models.CheckConstraint(
                condition=models.Q(email=Lower("email")),
                name="user_email_lowercase",
            ),
        ]

    def __str__(self):
        return self.username

    def clean(self):
        super().clean()
        if self.email:
            self.email = self.email.strip().lower()


class Profile(TimeStampedModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    bio = models.CharField(max_length=150, blank=True)
    avatar = models.ImageField(
        blank=True,
        upload_to=avatar_upload_to,
        validators=[avatar_extension_validator, validator_avatar_size],
    )
    is_private = models.BooleanField(default=False)
    followers_count = models.PositiveIntegerField(default=0)
    following_count = models.PositiveIntegerField(default=0)
    posts_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.user.username

    @property
    def avatar_url(self):

        if self.avatar:
            return self.avatar.url

        return static("img/default-avatar.svg")
