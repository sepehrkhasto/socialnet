import os
import uuid


def avatar_upload_to(instance, filename):
    ext = os.path.splitext(filename)[1].lower()
    path = f"avatars/{instance.user_id}/{uuid.uuid4().hex}{ext}"
    return path
