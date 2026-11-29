import logging
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import User
from apps.accounts.services import purge_account

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Permanently delete accounts whose 30-day grace period has ended."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=30)
        user_ids = list(
            User.objects.filter(deletion_requested_at__lt=cutoff).values_list("pk", flat=True)
        )
        self.stdout.write(f"Accounts past the grace period: {len(user_ids)}")

        purged = 0
        skipped = 0
        failed = 0

        for user_id in user_ids:
            try:
                if purge_account(user_id=user_id, cutoff=cutoff):
                    purged += 1
                else:
                    skipped += 1
            except Exception:
                failed += 1
                logger.exception("Account purge failed: user_id=%s", user_id)

        self.stdout.write(f"Deleted {purged}, skipped {skipped}, failed {failed}.")
        if failed:
            self.stderr.write("Some accounts could not be deleted. Check the logs.")
