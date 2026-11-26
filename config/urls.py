from django.conf import settings
from django.contrib import admin
from django.urls import include, path

from apps.accounts.views import ProfileView

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("@<str:username>/", ProfileView.as_view(), name="profile"),
    path("", include("apps.core.urls")),
    # Uncomment each line once that app has its own urls.py with `app_name = "..."`:
    # path("", include("apps.posts.urls")),
    # path("", include("apps.relationships.urls")),
    # path("reports/", include("apps.moderation.urls")),
    # path("match/", include("apps.matching.urls")),
]

if settings.DEBUG:
    # In development Django serves uploaded files itself.
    # In production Nginx serves /media/ — Django never does.
    from django.conf.urls.static import static

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

    if "debug_toolbar" in settings.INSTALLED_APPS:
        urlpatterns += [path("__debug__/", include("debug_toolbar.urls"))]
