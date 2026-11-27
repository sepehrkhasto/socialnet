from django.urls import path

from . import views

app_name = "relationships"

urlpatterns = [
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
]
