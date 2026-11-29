from django.core.management.base import BaseCommand
from django.db.models import Count

from apps.accounts.models import User


class Command(BaseCommand):
    help = "Recalculate every profile's follower and following counts from the Follow table."

    def handle(self, *args, **options):
        users = User.objects.select_related("profile").annotate(
            real_followers=Count("followers", distinct=True),
            real_following=Count("following", distinct=True),
        )

        checked = 0
        fixed = 0
        for user in users.iterator(chunk_size=500):
            checked += 1
            profile = user.profile
            if (
                profile.followers_count == user.real_followers
                and profile.following_count == user.real_following
            ):
                continue

            profile.followers_count = user.real_followers
            profile.following_count = user.real_following
            profile.save(update_fields=["followers_count", "following_count"])
            fixed += 1

        self.stdout.write(f"Checked {checked} profiles, fixed {fixed}.")
