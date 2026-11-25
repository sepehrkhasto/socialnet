from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render
from django.views import View

from .forms import SignupForm
from .services import register_user


class SignUpView(View):
    template_name = "accounts/signup.html"

    def get(self, request):
        form = SignupForm()
        return render(request, self.template_name, {"form": form})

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
