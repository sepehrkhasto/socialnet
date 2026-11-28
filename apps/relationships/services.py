import logging

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import F, Q

from apps.accounts.models import Profile

from .models import Block, Follow, FollowRequest

logger = logging.getLogger(__name__)


@transaction.atomic
def follow_user(*, follower, target):
    if follower == target:
        raise ValidationError("You can't follow yourself.", code="follow_self")

    if not target.is_active or target.deletion_requested_at is not None:
        raise ValidationError("You can't follow this account.", code="follow_blocked")

    blocked = Block.objects.filter(
        Q(blocker=follower, blocked=target) | Q(blocker=target, blocked=follower)
    ).exists()
    if blocked:
        raise ValidationError("You can't follow this account.", code="follow_blocked")

    if Follow.objects.filter(follower=follower, following=target).exists():
        return "following"

    if target.profile.is_private:
        FollowRequest.objects.get_or_create(requester=follower, target=target)
        return "requested"

    _, created = Follow.objects.get_or_create(follower=follower, following=target)
    if created:
        Profile.objects.filter(user=follower).update(following_count=F("following_count") + 1)
        Profile.objects.filter(user=target).update(followers_count=F("followers_count") + 1)
        logger.info("Follow created: follower_id=%s target_id=%s", follower.pk, target.pk)

    return "following"


@transaction.atomic
def unfollow_user(*, follower, target):
    deleted, _ = Follow.objects.filter(follower=follower, following=target).delete()
    if not deleted:
        return False

    Profile.objects.filter(user=follower, following_count__gt=0).update(
        following_count=F("following_count") - 1
    )
    Profile.objects.filter(user=target, followers_count__gt=0).update(
        followers_count=F("followers_count") - 1
    )
    logger.info("Follow removed: follower_id=%s target_id=%s", follower.pk, target.pk)
    return True


def cancel_follow_request(*, requester, target):
    deleted, _ = FollowRequest.objects.filter(requester=requester, target=target).delete()
    if not deleted:
        return False

    logger.info("Follow request cancelled: requester_id=%s target_id=%s", requester.pk, target.pk)
    return True


@transaction.atomic
def approve_follow_request(*, owner, requester):
    deleted, _ = FollowRequest.objects.filter(requester=requester, target=owner).delete()
    if not deleted:
        return False

    _, created = Follow.objects.get_or_create(follower=requester, following=owner)
    if created:
        Profile.objects.filter(user=requester).update(following_count=F("following_count") + 1)
        Profile.objects.filter(user=owner).update(followers_count=F("followers_count") + 1)
        logger.info("Follow request approved: requester_id=%s owner_id=%s", requester.pk, owner.pk)

    return True


def decline_follow_request(*, owner, requester):
    deleted, _ = FollowRequest.objects.filter(requester=requester, target=owner).delete()
    if not deleted:
        return False

    logger.info("Follow request declined: requester_id=%s owner_id=%s", requester.pk, owner.pk)
    return True


@transaction.atomic
def block_user(*, blocker, blocked):
    if blocker == blocked:
        raise ValidationError("You can't block yourself.", code="block_self")

    _, created = Block.objects.get_or_create(blocker=blocker, blocked=blocked)
    if not created:
        return False

    unfollow_user(follower=blocker, target=blocked)
    unfollow_user(follower=blocked, target=blocker)
    cancel_follow_request(requester=blocker, target=blocked)
    cancel_follow_request(requester=blocked, target=blocker)

    logger.info("Block created: blocker_id=%s blocked_id=%s", blocker.pk, blocked.pk)
    return True


def unblock_user(*, blocker, blocked):
    deleted, _ = Block.objects.filter(blocker=blocker, blocked=blocked).delete()
    if not deleted:
        return False

    logger.info("Block removed: blocker_id=%s blocked_id=%s", blocker.pk, blocked.pk)
    return True


@transaction.atomic
def approve_all_follow_requests(*, owner):
    follow_requests = FollowRequest.objects.filter(target=owner).select_related("requester")

    for req in follow_requests:
        approve_follow_request(requester=req.requester, owner=owner)
