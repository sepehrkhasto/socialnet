from django.urls import path

from . import views

app_name = "relationships"

urlpatterns = [
    path("follow-requests/", views.FollowRequestListView.as_view(), name="follow_requests"),
    path("blocked-accounts/", views.BlockedListView.as_view(), name="blocked_accounts"),
    path("@<str:username>/followers/", views.FollowersListView.as_view(), name="followers"),
    path("@<str:username>/following/", views.FollowingListView.as_view(), name="following"),
    path("@<str:username>/follow/", views.FollowView.as_view(), name="follow"),
    path("@<str:username>/unfollow/", views.UnfollowView.as_view(), name="unfollow"),
    path(
        "@<str:username>/cancel-request/",
        views.CancelFollowRequestView.as_view(),
        name="cancel_request",
    ),
    path(
        "@<str:username>/approve-request/",
        views.ApproveFollowRequestView.as_view(),
        name="approve_request",
    ),
    path(
        "@<str:username>/decline-request/",
        views.DeclineFollowRequestView.as_view(),
        name="decline_request",
    ),
    path("@<str:username>/block/", views.BlockView.as_view(), name="block"),
    path("@<str:username>/unblock/", views.UnblockView.as_view(), name="unblock"),
    path("follow-requests/", views.FollowRequestListView.as_view(), name="follow_requests"),
    path("blocked-accounts/", views.BlockedListView.as_view(), name="blocked_accounts"),
    path("@<str:username>/followers/", views.FollowersListView.as_view(), name="followers"),
    path("@<str:username>/following/", views.FollowingListView.as_view(), name="following"),
]
