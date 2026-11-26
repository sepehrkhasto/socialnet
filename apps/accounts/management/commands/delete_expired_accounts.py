from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User


class Command(BaseCommand):
    help = "Permanently delete accounts whose 30-day grace period has ended."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=30)
        expired = User.objects.filter(deletion_requested_at__lt=cutoff)

        count = expired.count()
        self.stdout.write(f"Accounts past the grace period: {count}")

        expired.delete()
        self.stdout.write(f"Deleted {count} account(s).")
