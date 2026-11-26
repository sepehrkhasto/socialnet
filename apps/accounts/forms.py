from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

from .models import Profile, User
from .validators import (
    avatar_extension_validator,
    username_validator,
    validate_username_not_reserved,
    validator_avatar_size,
)


class SignupForm(forms.Form):
    username = forms.CharField(max_length=30)
    email = forms.EmailField()
    password1 = forms.CharField(widget=forms.PasswordInput, strip=False)
    password2 = forms.CharField(widget=forms.PasswordInput, strip=False)
    website = forms.CharField(required=False)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        return email

    def clean_username(self):
        username = self.cleaned_data["username"].strip().lower()
        username_validator(username)
        validate_username_not_reserved(username)
        return username

    def clean_website(self):
        website = self.cleaned_data["website"]
        if website:
            raise ValidationError(
                "We couldn't create your account. Please try again.",
                code="bot_suspected",
            )
        return website

    def clean(self):
        cleaned = super().clean()
        password1 = cleaned.get("password1")
        password2 = cleaned.get("password2")

        if password1 and password2 and password1 != password2:
            self.add_error("password2", "Passwords do not match.")
        elif password1:
            candidate = User(
                username=cleaned.get("username", ""),
                email=cleaned.get("email", ""),
            )
            try:
                validate_password(password1, user=candidate)
            except ValidationError as error:
                self.add_error("password1", error)
        return cleaned


class LoginForm(AuthenticationForm):
    error_messages = {
        **AuthenticationForm.error_messages,
        "invalid_login": "Incorrect username or password.",
    }

    def clean_username(self):
        username = self.cleaned_data["username"].strip().lower()
        return username


class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["bio"]


class AvatarForm(forms.Form):
    avatar = forms.ImageField(validators=[avatar_extension_validator, validator_avatar_size])


class DeleteAccountForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput, strip=False)

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user

    def clean_password(self):
        password = self.cleaned_data["password"]
        if not self.user.check_password(password):
            raise ValidationError(
                "That password isn't right.",
                code="password_incorrect",
            )
        return password


class PrivacyForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["is_private"]
