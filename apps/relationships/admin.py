from django.contrib import admin
from unfold.admin import ModelAdmin

from .models import Block, Follow, FollowRequest


class ReadOnlyRelationAdmin(ModelAdmin):
    """Look, don't touch.

    Following, requesting and blocking all have side effects that live in
    services.py: follower counts, private-account rules, removing follows when
    someone blocks. Saving or deleting a row here would skip all of that and
    leave the counts wrong. So staff can search and inspect these rows, but
    every change goes through the app itself.
    """

    list_per_page = 50
    date_hierarchy = "created_at"
    ordering = ("-created_at",)
    readonly_fields = ("created_at", "updated_at")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Follow)
class FollowAdmin(ReadOnlyRelationAdmin):
    list_display = ("follower", "following", "created_at")
    list_select_related = ("follower", "following")
    search_fields = ("follower__username", "following__username")
    fields = ("follower", "following", "created_at", "updated_at")


@admin.register(FollowRequest)
class FollowRequestAdmin(ReadOnlyRelationAdmin):
    list_display = ("requester", "target", "created_at")
    list_select_related = ("requester", "target")
    search_fields = ("requester__username", "target__username")
    fields = ("requester", "target", "created_at", "updated_at")


@admin.register(Block)
class BlockAdmin(ReadOnlyRelationAdmin):
    list_display = ("blocker", "blocked", "created_at")
    list_select_related = ("blocker", "blocked")
    search_fields = ("blocker__username", "blocked__username")
    fields = ("blocker", "blocked", "created_at", "updated_at")
