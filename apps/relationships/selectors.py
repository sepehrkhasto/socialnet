from .models import Block, Follow, FollowRequest


def has_incoming_request(*, viewer, target):
    if not viewer.is_authenticated:
        return False
    return FollowRequest.objects.filter(requester=target, target=viewer).exists()


def relationship_state(*, viewer, target):

    if not viewer.is_authenticated:
        return "anonymous"

    if viewer == target:
        return "self"

    if Block.objects.filter(blocker=target, blocked=viewer).exists():
        return "blocked_by"

    if Block.objects.filter(blocker=viewer, blocked=target).exists():
        return "blocked"

    if FollowRequest.objects.filter(requester=viewer, target=target).exists():
        return "requested"

    if Follow.objects.filter(follower=viewer, following=target).exists():
        return "following"

    if Follow.objects.filter(follower=target, following=viewer).exists():
        return "followed_by"

    return "follow"


def can_view_posts(*, viewer, target):

    if not viewer.is_authenticated and not target.profile.is_private:
        return True
    if not viewer.is_authenticated and target.profile.is_private:
        return False
    state = relationship_state(viewer=viewer, target=target)

    if state == "self":
        return True

    if state in ("blocked", "blocked_by"):
        return False

    if not target.profile.is_private:
        return True

    return state == "following"


def followers_of(*, user, oldest_first=False):
    ordering = "created_at" if oldest_first else "-created_at"
    return (
        Follow.objects.filter(
            following=user,
            follower__is_active=True,
            follower__deletion_requested_at__isnull=True,
        )
        .select_related("follower__profile")
        .order_by(ordering)
    )


def following_of(*, user, oldest_first=False):

    ordering = "created_at" if oldest_first else "-created_at"
    return (
        Follow.objects.filter(
            follower=user,
            following__is_active=True,
            following__deletion_requested_at__isnull=True,
        )
        .select_related("following__profile")
        .order_by(ordering)
    )


def pending_requests_for(*, user, oldest_first=False):
    ordering = "created_at" if oldest_first else "-created_at"

    return (
        FollowRequest.objects.filter(
            target=user,
            requester__is_active=True,
            requester__deletion_requested_at__isnull=True,
        )
        .select_related("requester__profile")
        .order_by(ordering)
    )


def blocked_users_of(*, user):

    return (
        Block.objects.filter(
            blocker=user, blocked__is_active=True, blocked__deletion_requested_at__isnull=True
        )
        .select_related("blocked__profile")
        .order_by("-created_at")
    )
