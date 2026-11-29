from django.conf import settings


def environment_callback(request):
    """The badge in the admin header: which copy of halqe is this?"""
    if settings.DEBUG:
        return ["Development", "warning"]
    return ["Production", "danger"]
