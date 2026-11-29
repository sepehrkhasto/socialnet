from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from unfold.admin import ModelAdmin, StackedInline
from unfold.forms import AdminPasswordChangeForm
from unfold.forms import UserChangeForm as ThemedUserChangeForm
from unfold.forms import UserCreationForm as ThemedUserCreationForm

from .models import Profile, User


class UserCreationForm(ThemedUserCreationForm):
    class Meta(ThemedUserCreationForm.Meta):
        model = User
        fields = ("username", "email")


class UserChangeForm(ThemedUserChangeForm):
    class Meta(ThemedUserChangeForm.Meta):
        model = User
        fields = "__all__"


class ProfileInline(StackedInline):
    model = Profile
    can_delete = False
    fields = (
        "bio",
        "avatar",
        "is_private",
        "followers_count",
        "following_count",
        "posts_count",
    )
    readonly_fields = ("followers_count", "following_count", "posts_count")


@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    list_display = ("username", "email", "is_active", "is_staff", "created_at")
    list_filter = ("is_active", "is_staff", "is_superuser")
    search_fields = ("username", "email")
    ordering = ("-created_at",)
    readonly_fields = ("last_login", "created_at", "updated_at")

    fieldsets = (
        (None, {"fields": ("username", "email", "password")}),
        (
            "Permissions",
            {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")},
        ),
        ("Dates", {"fields": ("last_login", "created_at", "updated_at")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("username", "email", "usable_password", "password1", "password2"),
            },
        ),
    )

    def get_inlines(self, request, obj):
        # The signal creates the profile when the user is saved, so the add
        # page must not offer a second one: show the inline only when editing.
        if obj is None:
            return []
        return [ProfileInline]


@admin.register(Profile)
class ProfileAdmin(ModelAdmin):
    list_display = ("user", "is_private", "followers_count", "following_count", "posts_count")
    list_filter = ("is_private",)
    list_select_related = ("user",)
    search_fields = ("user__username", "user__email")
    readonly_fields = (
        "user",
        "followers_count",
        "following_count",
        "posts_count",
        "created_at",
        "updated_at",
    )

    def has_add_permission(self, request):
        return False
