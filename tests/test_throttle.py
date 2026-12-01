"""Login lockout and API rate limiting (spec 24.1)."""
import pytest
from django.core.cache import cache
from django.http import JsonResponse
from django.test import RequestFactory, override_settings
from django.urls import reverse

from apps.accounts.throttle import client_ip
from apps.api.decorators import api_rate_limit


def _request(remote, forwarded=None):
    request = RequestFactory().get("/")
    request.META["REMOTE_ADDR"] = remote
    if forwarded is not None:
        request.META["HTTP_X_FORWARDED_FOR"] = forwarded
    return request


@pytest.fixture(autouse=True)
def _clear_cache():
    cache.clear()
    yield
    cache.clear()


def test_login_locks_out_after_repeated_failures(client, user):
    url = reverse("accounts:login")
    with override_settings(LOGIN_THROTTLE={"limit": 2, "window": 300}):
        client.post(url, {"username": user.username, "password": "wrong"})
        client.post(url, {"username": user.username, "password": "wrong"})
        response = client.post(url, {"username": user.username, "password": "test-pass-123"})

    assert response.status_code == 429
    assert "تلاش" in response.content.decode()


def test_successful_login_clears_the_failure_counter(client, user):
    user.has_onboarded = True
    user.save(update_fields=["has_onboarded"])
    url = reverse("accounts:login")
    with override_settings(LOGIN_THROTTLE={"limit": 2, "window": 300}):
        client.post(url, {"username": user.username, "password": "wrong"})
        assert client.post(url, {"username": user.username, "password": "test-pass-123"}).status_code == 302
        client.logout()
        assert client.post(url, {"username": user.username, "password": "test-pass-123"}).status_code == 302


def test_api_rate_limit_rejects_the_next_call():
    calls = []

    @api_rate_limit("unit", setting_name="API_ATTEMPT_THROTTLE")
    def view(request):
        calls.append(1)
        return JsonResponse({"ok": True})

    request = RequestFactory().post("/api/v1/x/")
    request.user = type("U", (), {"is_authenticated": True, "pk": "u-1"})()

    with override_settings(API_ATTEMPT_THROTTLE={"limit": 1, "window": 60}):
        first = view(request)
        second = view(request)

    assert first.status_code == 200
    assert second.status_code == 429
    assert calls == [1]


def test_client_ip_ignores_forwarded_header_from_untrusted_peer():
    request = _request("203.0.113.9", "198.51.100.7")
    with override_settings(TRUSTED_PROXY_IPS=[]):
        assert client_ip(request) == "203.0.113.9"


def test_client_ip_trusts_forwarded_chain_from_private_proxy():
    request = _request("172.18.0.5", "198.51.100.7, 172.18.0.5")
    with override_settings(TRUSTED_PROXY_IPS=["172.16.0.0/12"]):
        assert client_ip(request) == "198.51.100.7"


def test_client_ip_skips_spoofed_left_entries():
    request = _request("172.18.0.5", "10.9.9.9, 198.51.100.7, 172.18.0.5")
    with override_settings(TRUSTED_PROXY_IPS=["172.16.0.0/12"]):
        assert client_ip(request) == "198.51.100.7"


def test_client_ip_falls_back_to_peer_without_forwarded():
    request = _request("172.18.0.5")
    with override_settings(TRUSTED_PROXY_IPS=["172.16.0.0/12"]):
        assert client_ip(request) == "172.18.0.5"
