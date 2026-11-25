from typing import Any

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponseBase
from django.shortcuts import redirect, render
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.debug import sensitive_post_parameters

from .forms import SignupForm
from .services import register_user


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
