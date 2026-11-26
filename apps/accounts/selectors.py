from django.shortcuts import get_object_or_404

from .models import Profile


def get_profile_by_username(*, username):

    return get_object_or_404(
        Profile.objects.select_related("user"),
        user__username=username.strip().lower(),
        user__is_active=True,
        user__deletion_requested_at__isnull=True,
    )
