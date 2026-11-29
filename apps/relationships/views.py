from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import ValidationError
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse
from django.views import View
from django.views.generic import ListView

from apps.accounts.selectors import get_profile_by_username
from apps.core.utils import safe_next_url

from .models import Follow
from .selectors import (
    blocked_users_of,
    can_view_posts,
    followers_of,
    following_of,
    pending_requests_for,
    relationship_state,
)
from .services import (
    approve_follow_request,
    block_user,
    cancel_follow_request,
    decline_follow_request,
    follow_user,
    unblock_user,
    unfollow_user,
)


class RelationshipActionView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def get_target(self):
        profile = get_profile_by_username(username=self.kwargs["username"])
        return profile.user

    def get_fallback_url(self, target):
        return reverse("profile", kwargs={"username": target.username})

    def redirect_back(self, target):
        return redirect(safe_next_url(self.request, fallback=self.get_fallback_url(target)))


class FollowView(RelationshipActionView):
    def post(self, request, *args, **kwargs):
        target = self.get_target()

        try:
            result = follow_user(follower=request.user, target=target)
        except ValidationError as e:
            messages.error(request, e.messages[0])
            return self.redirect_back(target)

        if result == "requested":
            messages.success(
                request,
                f"Follow request sent to @{target.username}. They'll see it in their requests.",
            )
        else:
            messages.success(request, f"You're now following @{target.username}.")

        return self.redirect_back(target)


class UnfollowView(RelationshipActionView):
    def post(self, request, *args, **kwargs):
        target = self.get_target()

        if unfollow_user(follower=request.user, target=target):
            messages.success(request, f"You unfollowed @{target.username}.")
        else:
            messages.info(request, f"You weren't following @{target.username}.")

        return self.redirect_back(target)


class CancelFollowRequestView(RelationshipActionView):
    def post(self, request, *args, **kwargs):
        target = self.get_target()

        if cancel_follow_request(requester=request.user, target=target):
            messages.success(request, f"Follow request to @{target.username} cancelled.")
        else:
            messages.info(request, f"There's no pending request to @{target.username}.")

        return self.redirect_back(target)


class ReturnToFollowRequestsMixin:
    def get_fallback_url(self, target):
        return reverse("relationships:follow_requests")


class ApproveFollowRequestView(ReturnToFollowRequestsMixin, RelationshipActionView):
    def post(self, request, *args, **kwargs):
        requester = self.get_target()

        if approve_follow_request(owner=request.user, requester=requester):
            messages.success(request, f"@{requester.username} now follows you.")
        else:
            messages.info(request, "This request is no longer pending.")

        return self.redirect_back(requester)


class DeclineFollowRequestView(ReturnToFollowRequestsMixin, RelationshipActionView):
    def post(self, request, *args, **kwargs):
        requester = self.get_target()

        if decline_follow_request(owner=request.user, requester=requester):
            messages.success(request, f"You declined @{requester.username}'s request.")
        else:
            messages.info(request, "This request is no longer pending.")

        return self.redirect_back(requester)

class BlockView(RelationshipActionView):
    def post(self, request, *args, **kwargs):
        target = self.get_target()

        try:
            blocked = block_user(blocker=request.user, blocked=target)
        except ValidationError as e:
            messages.error(request, e.messages[0])
            return self.redirect_back(target)

        if blocked:
            messages.success(
                request,
                f"You blocked @{target.username}. They can't find your profile or follow you.",
            )
        else:
            messages.info(request, f"You've already blocked @{target.username}.")

        return self.redirect_back(target)


class UnblockView(RelationshipActionView):
    def post(self, request, *args, **kwargs):
        target = self.get_target()

        if unblock_user(blocker=request.user, blocked=target):
            messages.success(
                request,
                f"You unblocked @{target.username}. They can find your profile again.",
            )
        else:
            messages.info(request, f"@{target.username} isn't blocked.")

        return self.redirect_back(target)


class ProfileFollowListView(LoginRequiredMixin, ListView):
    paginate_by = 30
    template_name = "relationships/follow_list.html"
    context_object_name = "follows"
    list_kind = None

    def get(self, request, *args, **kwargs):
        profile = get_profile_by_username(username=self.kwargs["username"])
        self.target = profile.user

        state = relationship_state(viewer=request.user, target=self.target)
        if state == "blocked_by":
            raise Http404

        self.can_view = can_view_posts(state=state, target=self.target)
        self.sort = "oldest" if request.GET.get("sort") == "oldest" else "newest"

        return super().get(request, *args, **kwargs)

    def get_queryset(self):
        if not self.can_view:
            return Follow.objects.none()

        return self.get_list()

    def get_list(self):
        raise NotImplementedError

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["target"] = self.target
        context["can_view"] = self.can_view
        context["sort"] = self.sort
        context["list_kind"] = self.list_kind
        return context


class FollowersListView(ProfileFollowListView):
    list_kind = "followers"

    def get_list(self):
        return followers_of(user=self.target, oldest_first=self.sort == "oldest")


class FollowingListView(ProfileFollowListView):
    list_kind = "following"

    def get_list(self):
        return following_of(user=self.target, oldest_first=self.sort == "oldest")


class FollowRequestListView(LoginRequiredMixin, ListView):
    paginate_by = 30
    template_name = "relationships/follow_requests.html"
    context_object_name = "follow_requests"

    def get_queryset(self):
        return pending_requests_for(user=self.request.user)


class BlockedListView(LoginRequiredMixin, ListView):
    paginate_by = 30
    template_name = "relationships/blocked_list.html"
    context_object_name = "blocks"

    def get_queryset(self):
        return blocked_users_of(user=self.request.user)
