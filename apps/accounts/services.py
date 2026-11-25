from .models import User


def register_user(*, username, email, password):

    user = User.objects.create_user(username=username, email=email, password=password)
    return user
