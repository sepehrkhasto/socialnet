from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("signup/", views.SignUpView.as_view(), name="signup"),
    path("login/", views.SignInView.as_view(), name="login"),
    path("logout/", LogoutView.as_view(), name="logout"),
    path("password-reset/", views.ResetPasswordView.as_view(), name="password_reset"),
    path("password-reset/sent/", views.ResetPasswordDoneView.as_view(), name="password_reset_done"),
    path(
        "reset/<uidb64>/<token>/",
        views.ResetPasswordConfirmView.as_view(),
        name="password_reset_confirm",
    ),
    path("reset/done/", views.ResetPasswordCompleteView.as_view(), name="password_reset_complete"),
    path("profile/edit/", views.EditProfileView.as_view(), name="profile_edit"),
    path("profile/avatar/", views.AvatarUploadView.as_view(), name="avatar_upload"),
    path("settings/", views.SettingsView.as_view(), name="settings"),
    path("settings/privacy/", views.PrivacyView.as_view(), name="settings_privacy"),
    path("settings/password/", views.ChangePasswordView.as_view(), name="password_change"),
    path("settings/delete/", views.DeleteAccountView.as_view(), name="delete_account"),
]
