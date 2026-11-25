from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.dispatch import receiver

from .models import Profile, User


@receiver(post_save, sender=User)
def create_profile_for_new_user(sender, instance, created, raw, **kwargs):
    if raw or not created:
        return
    Profile.objects.get_or_create(user=instance)


@receiver(post_delete, sender=Profile)
def delete_avatar_file(sender, instance, **kwargs):
    if not instance.avatar:
        return
    storage = instance.avatar.storage
    name = instance.avatar.name
    transaction.on_commit(lambda: storage.delete(name))
