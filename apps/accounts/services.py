import logging
from io import BytesIO

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import IntegrityError, transaction
from django.utils import timezone
from PIL import Image, ImageOps, UnidentifiedImageError

from apps.relationships.services import approve_all_follow_requests, unfollow_user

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


@transaction.atomic
def set_privacy(*, profile, is_private):
    if profile.is_private and not is_private:
        approve_all_follow_requests(owner=profile.user)

    profile.is_private = is_private
    profile.save(update_fields=["is_private", "updated_at"])
    logger.info("Privacy changed: profile_id=%s is_private=%s", profile.pk, is_private)
    return profile


def request_account_deletion(*, user):
    user.deletion_requested_at = timezone.now()
    user.save(update_fields=["deletion_requested_at", "updated_at"])
    logger.info("Account deletion requested: user_id=%s", user.id)
    return user


def cancel_account_deletion(*, user):
    user.deletion_requested_at = None
    user.save(update_fields=["deletion_requested_at", "updated_at"])
    logger.info("Account deletion cancelled: user_id=%s", user.id)
    return user


@transaction.atomic
def purge_account(*, user_id, cutoff):
    user = (
        User.objects.select_for_update()
        .filter(pk=user_id, deletion_requested_at__lt=cutoff)
        .first()
    )
    if user is None:
        return False

    for follow in user.following.select_related("following"):
        unfollow_user(follower=user, target=follow.following)

    for follow in user.followers.select_related("follower"):
        unfollow_user(follower=follow.follower, target=user)

    user.delete()
    logger.info("Account purged: user_id=%s", user_id)
    return True


@transaction.atomic
def set_avatar(*, profile, image_file):
    limits = settings.SOCIAL

    # 1. Open the image and trust its content, not its file name.
    try:
        image = Image.open(image_file)
    except (UnidentifiedImageError, OSError) as err:
        raise ValidationError(
            {"avatar": "This file isn't an image we can read."},
            code="avatar_invalid",
        ) from err

    if image.format not in limits["ALLOWED_IMAGE_FORMATS"]:
        raise ValidationError(
            {"avatar": "Use a JPEG, PNG or WebP image."},
            code="avatar_format",
        )

    # A small file can unpack into a gigantic picture (a "decompression bomb").
    # width and height come from the file header, before any pixel is decoded.
    if image.width * image.height > limits["AVATAR_MAX_PIXELS"]:
        raise ValidationError(
            {"avatar": "This image is too big. Try a smaller photo."},
            code="avatar_too_many_pixels",
        )

    # 2. Phones store "rotate me" in EXIF. Apply it to the pixels now,
    #    because step 4 drops all EXIF.
    image = ImageOps.exif_transpose(image)

    # 3. Shrink so the longest side fits. Keeps the shape, never enlarges.
    max_side = limits["AVATAR_MAX_SIDE"]
    image.thumbnail((max_side, max_side))

    # 4. Write a brand-new WebP file in memory. Only pixels are written, so the
    #    upload's EXIF (camera, date, GPS location) does not survive.
    if image.mode not in ("RGB", "RGBA"):
        image = image.convert("RGBA")
    buffer = BytesIO()
    image.save(buffer, format="WEBP", quality=85)

    # 5. Store the new file and point the profile at it. The old file is deleted
    #    only after the database change is committed.
    storage = profile.avatar.storage
    old_name = profile.avatar.name or None

    profile.avatar.save("avatar.webp", ContentFile(buffer.getvalue()), save=False)
    try:
        profile.save(update_fields=["avatar", "updated_at"])
    except Exception:
        storage.delete(profile.avatar.name)  # don't leave an orphan file behind
        raise

    if old_name:
        transaction.on_commit(lambda: storage.delete(old_name))

    logger.info("Avatar updated: profile_id=%s", profile.pk)
    return profile
