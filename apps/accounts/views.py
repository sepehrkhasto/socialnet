from typing import Any

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import (
    LoginView,
    PasswordChangeView,
    PasswordResetCompleteView,
    PasswordResetConfirmView,
    PasswordResetDoneView,
    PasswordResetView,
)
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import ValidationError
from django.http import Http404, HttpRequest, HttpResponseBase
from django.shortcuts import redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.debug import sensitive_post_parameters
from django.views.generic import DetailView, TemplateView, UpdateView

from apps.core.ratelimit import get_client_ip, is_rate_limited
from apps.relationships.selectors import can_view_posts, has_incoming_request, relationship_state

from .forms import AvatarForm, DeleteAccountForm, LoginForm, PrivacyForm, ProfileForm, SignupForm
from .selectors import get_profile_by_username
from .services import (
    cancel_account_deletion,
    register_user,
    request_account_deletion,
    set_avatar,
    set_privacy,
    update_profile,
)


class SignUpView(View):
    template_name = "accounts/signup.html"

    def dispatch(self, request: HttpRequest, *args: Any, **kwargs: Any) -> HttpResponseBase:

        if request.user.is_authenticated:
            return redirect(settings.LOGIN_REDIRECT_URL)

        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = SignupForm()
        return render(request, self.template_name, {"form": form})

    @method_decorator(sensitive_post_parameters("email", "password1", "password2"))
    def post(self, request):
        ip = get_client_ip(request)

        if is_rate_limited(key=f"signup:{ip}", limit=5, window=60 * 60):
            form = SignupForm(request.POST)
            form.add_error(None, "Too many sign-ups from your network. Try again in an hour.")
            return render(request, self.template_name, {"form": form}, status=429)

        form = SignupForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            try:
                register_user(
                    username=data["username"],
                    email=data["email"],
                    password=data["password1"],
                )
            except ValidationError as error:
                form.add_error(None, error)
            else:
                return redirect("accounts:login")
        return render(request, self.template_name, {"form": form})


class SignInView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        response = super().form_valid(form)
        user = form.get_user()
        if user.deletion_requested_at:
            cancel_account_deletion(user=user)
            messages.success(self.request, "Welcome back! Your account won't be deleted.")
        return response


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:settings")
    success_message = "Your password has been changed."


class ResetPasswordView(PasswordResetView):
    template_name = "accounts/password_reset.html"
    email_template_name = "accounts/emails/password_reset.txt"
    subject_template_name = "accounts/emails/password_reset_subject.txt"
    success_url = reverse_lazy("accounts:password_reset_done")

    def form_valid(self, form):
        ip = get_client_ip(self.request)
        email = form.cleaned_data["email"].strip().lower()

        too_many_from_ip = is_rate_limited(key=f"reset-ip:{ip}", limit=5, window=60 * 60)
        too_many_for_email = is_rate_limited(key=f"reset-email:{email}", limit=3, window=60 * 60)

        if too_many_from_ip or too_many_for_email:
            return redirect(self.success_url)

        return super().form_valid(form)


class ResetPasswordDoneView(PasswordResetDoneView):
    template_name = "accounts/password_reset_sent.html"


class ResetPasswordConfirmView(PasswordResetConfirmView):
    template_name = "accounts/password_reset_confirm.html"
    success_url = reverse_lazy("accounts:password_reset_complete")


class ResetPasswordCompleteView(PasswordResetCompleteView):
    template_name = "accounts/password_reset_complete.html"


class ProfileView(DetailView):
    template_name = "accounts/profile.html"
    context_object_name = "profile"

    def get_object(self, queryset=None):
        profile = get_profile_by_username(username=self.kwargs["username"])

        self.relationship = relationship_state(viewer=self.request.user, target=profile.user)
        if self.relationship == "blocked_by":
            raise Http404

        return profile

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        target = self.object.user
        viewer = self.request.user

        context["relationship"] = self.relationship
        context["has_incoming_request"] = has_incoming_request(viewer=viewer, target=target)
        context["can_view"] = can_view_posts(state=self.relationship, target=target)
        return context


class EditProfileView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = "accounts/profile_edit.html"
    success_message = "Profile updated."

    def get_object(self, queryset=None):
        return self.request.user.profile

    def get_success_url(self):
        return reverse("profile", kwargs={"username": self.request.user.username})

    def form_valid(self, form):
        data = form.cleaned_data
        update_profile(profile=self.object, bio=data["bio"])
        messages.success(self.request, self.success_message)
        return redirect(self.get_success_url())


class PrivacyView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request):
        form = PrivacyForm(request.POST)
        if not form.is_valid():
            messages.error(request, "Couldn't update your privacy setting. Try again.")
            return redirect("accounts:settings")

        is_private = form.cleaned_data["is_private"]
        set_privacy(profile=request.user.profile, is_private=is_private)

        if is_private:
            messages.success(
                request,
                "Your account is now private. Only approved followers can see your posts.",
            )
        else:
            messages.success(request, "Your account is now public. Anyone can see your posts.")

        return redirect("accounts:settings")


class DeleteAccountView(LoginRequiredMixin, View):
    template_name = "accounts/delete_account.html"

    def get(self, request):
        form = DeleteAccountForm(user=request.user)
        return render(request, self.template_name, {"form": form})

    @method_decorator(sensitive_post_parameters("password"))
    def post(self, request):
        form = DeleteAccountForm(request.POST, user=request.user)
        if not form.is_valid():
            return render(request, self.template_name, {"form": form})

        request_account_deletion(user=request.user)
        logout(request)
        messages.success(
            request,
            "Your account will be deleted in 30 days. Log in before then to keep it.",
        )
        return redirect("core:home")


class AvatarUploadView(LoginRequiredMixin, View):
    http_method_names = ["post"]

    def post(self, request):
        form = AvatarForm(request.POST, request.FILES)
        if not form.is_valid():
            messages.error(
                request, "Couldn't update your photo. Try a JPEG, PNG or WebP under 2 MB."
            )
            return redirect("accounts:profile_edit")

        try:
            set_avatar(profile=request.user.profile, image_file=form.cleaned_data["avatar"])
        except ValidationError:
            messages.error(request, "Couldn't update your photo. Try a different image.")
        else:
            messages.success(request, "Profile photo updated.")

        return redirect("accounts:profile_edit")


class SettingsView(LoginRequiredMixin, TemplateView):
    template_name = "accounts/settings.html"
