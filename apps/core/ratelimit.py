from django.core.cache import cache


def get_client_ip(request):
    # TODO(D1): behind PythonAnywhere's proxy, read the real IP from a trusted header

    return request.META.get("REMOTE_ADDR", "")


def is_rate_limited(*, key, limit, window):
    cache.add(key, 0, timeout=window)

    try:
        number = cache.incr(key)
    except ValueError:
        # the entry expired between add() and incr(): start a fresh window
        cache.add(key, 1, timeout=window)
        number = 1
    return number > limit
