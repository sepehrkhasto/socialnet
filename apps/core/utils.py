import os
import uuid

from django.utils.http import url_has_allowed_host_and_scheme


def avatar_upload_to(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    path = f"avatars/{instance.user_id}/{uuid.uuid4().hex}{ext}"
    return path


def safe_next_url(request, fallback):
    next_url = request.POST.get("next") or request.GET.get("next")

    if next_url and url_has_allowed_host_and_scheme(
        url=next_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return next_url

    return fallback
