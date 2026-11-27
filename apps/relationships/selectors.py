from .models import Block, Follow, FollowRequest


def relationship_state(*, viewer, target):

    if not viewer.is_authenticated:
        return "anonymous"

    if viewer == target :
        return "self"

    if Block.objects.filter(blocker=target, blocked=viewer).exists():
        return"blocked_by"

    if Block.objects.filter(blocker=viewer, blocked=target).exists():
        return"blocked"

    if FollowRequest.objects.filter(requester=viewer,target=target).exists():
        return"requested"

    if Follow.objects.filter(follower=viewer, following=target).exists():
        return"following"

    if Follow.objects.filter(follower=target, following=viewer).exists():
        return "followed_by"



    return "follow"
