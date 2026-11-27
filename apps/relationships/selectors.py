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
