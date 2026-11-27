"""API request correlation: every API response carries X-Request-ID and an
unhandled error becomes a JSON envelope instead of Django's HTML 500."""
import json

import pytest
from django.http import JsonResponse
from django.test import RequestFactory

from apps.api.middleware import ApiRequestIdMiddleware


def _boom(request):
    raise RuntimeError("boom")


def test_non_api_exception_propagates():
    middleware = ApiRequestIdMiddleware(_boom)
    with pytest.raises(RuntimeError):
        middleware(RequestFactory().get("/today/"))


def test_api_exception_becomes_json_500_with_request_id():
    middleware = ApiRequestIdMiddleware(_boom)
    response = middleware(RequestFactory().get("/api/v1/x/", HTTP_X_REQUEST_ID="trace-1"))

    assert response.status_code == 500
    assert response["X-Request-ID"] == "trace-1"
    body = json.loads(response.content)
    assert body["ok"] is False
    assert body["error"]["request_id"] == "trace-1"


def test_success_response_gets_generated_request_id():
    middleware = ApiRequestIdMiddleware(lambda request: JsonResponse({"ok": True}))
    response = middleware(RequestFactory().get("/api/v1/x/"))
    assert response["X-Request-ID"]


@pytest.mark.django_db
def test_api_view_echoes_incoming_request_id(client, user):
    client.force_login(user)
    response = client.get("/api/v1/me/", HTTP_X_REQUEST_ID="abc-123")
    assert response.status_code == 200
    assert response["X-Request-ID"] == "abc-123"


def test_api_error_envelope_uses_the_same_request_id(client):
    response = client.get("/api/v1/me/", HTTP_X_REQUEST_ID="trace-9")
    assert response.status_code == 401
    body = json.loads(response.content)
    assert body["error"]["request_id"] == "trace-9"
    assert response["X-Request-ID"] == "trace-9"
