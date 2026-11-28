"""Root URL configuration (spec 17.1 page map, Phase A subset)."""
from apps.accounts import views as accounts_views
from apps.ai import views as ai_views
from apps.content import views as content_views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from .pwa import service_worker

urlpatterns = [
    path("sw.js", service_worker, name="service_worker"),
    path("media/<path:path>", content_views.serve_media, name="media"),
    path("admin/", admin.site.urls),
    path("healthz/", accounts_views.healthz),
    path("api/v1/", include("apps.api.urls")),
    path("accounts/", include("apps.accounts.urls")),
    path("settings/", accounts_views.settings_view, name="settings"),
    path("manage/", accounts_views.manage_view, name="manage"),
    path("settings/ai/", ai_views.settings_page, name="ai_settings"),
    path("settings/transcripts/", content_views.transcripts, name="transcripts"),
    path("settings/export/", accounts_views.export_data, name="settings_export"),
    path("ai/", include("apps.ai.urls")),
    path("vocabulary/", include("apps.content.urls")),
    path("grammar/", include("apps.grammar.urls")),
    path("placement/", include("apps.placement.urls")),
    path("speaking/", include("apps.speaking.urls")),
    path("", include("apps.curriculum.urls")),
    path("learn/", include("apps.learning.urls")),
    path("reviews/", include("apps.reviews.urls")),
    path("mistakes/", include("apps.mistakes.urls")),
]

handler403 = "apps.accounts.views.permission_denied"
handler404 = "apps.accounts.views.not_found"
handler500 = "apps.accounts.views.server_error"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
