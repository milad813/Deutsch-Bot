"""Static/media paths and defense-in-depth headers (spec 24.1/24.2)."""
from django.conf import settings


def test_static_and_media_urls_are_absolute_paths():
    assert settings.STATIC_URL.startswith("/")
    assert settings.MEDIA_URL.startswith("/")


def test_pages_send_security_headers(client, db):
    response = client.get("/")
    assert response["X-Frame-Options"] == "DENY"
    assert "default-src 'self'" in response["Content-Security-Policy"]
    assert response["Referrer-Policy"]
    assert "camera=()" in response["Permissions-Policy"]
