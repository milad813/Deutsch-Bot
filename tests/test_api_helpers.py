"""Behaviour tests for the Task 3 API helpers and the CSRF split ruling.

These guard the shared helpers (`wants_partial`, `partial_json`, `api_methods`,
`api_login_required`, `json_body`) and lock the ruling that browser HTML keeps
the rendered CSRF failure page (400) while `/api/` paths return the JSON 403
`csrf_failed` envelope.
"""
import json

import pytest
from django.contrib.auth.models import AnonymousUser
from django.test import Client, RequestFactory
from django.urls import reverse

from apps.api.decorators import api_login_required, api_methods, json_body
from apps.api.partials import partial_json, wants_partial
from apps.api.responses import ok_response


def test_wants_partial_only_get_with_partial_one():
    factory = RequestFactory()
    assert wants_partial(factory.get("/", {"partial": "1"})) is True
    assert wants_partial(factory.get("/")) is False
    assert wants_partial(factory.get("/", {"partial": "0"})) is False
    assert wants_partial(factory.post("/?partial=1")) is False


def test_partial_json_renders_fragment_envelope():
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    response = partial_json(
        request,
        template="partials/nav_items.html",
        context={"nav_key": "today", "variant": "bottom"},
        title="امروز",
        nav_key="today",
    )
    assert response.status_code == 200
    body = json.loads(response.content)
    assert body["ok"] is True
    assert body["data"]["title"] == "امروز"
    assert body["data"]["nav_key"] == "today"
    assert 'data-nav-key="today"' in body["data"]["html"]
    assert 'aria-current="page"' in body["data"]["html"]


def test_api_methods_rejects_wrong_method_with_json_405():
    @api_methods("POST")
    def view(request):
        return ok_response()

    response = view(RequestFactory().get("/x"))
    assert response.status_code == 405
    body = json.loads(response.content)
    assert body["ok"] is False
    assert body["error"]["code"] == "method_not_allowed"

    response = view(RequestFactory().post("/x"))
    assert response.status_code == 200
    assert json.loads(response.content)["ok"] is True


def test_api_login_required_returns_json_401_for_anonymous():
    @api_login_required
    def view(request):
        return ok_response()

    request = RequestFactory().get("/x")
    request.user = AnonymousUser()
    response = view(request)
    assert response.status_code == 401
    body = json.loads(response.content)
    assert body["ok"] is False
    assert body["error"]["code"] == "auth_required"


def test_json_body_empty_invalid_and_non_object():
    factory = RequestFactory()
    assert json_body(factory.post("/x", data="", content_type="application/json")) == {}

    with pytest.raises(ValueError):
        json_body(factory.post("/x", data="{", content_type="application/json"))

    with pytest.raises(ValueError):
        json_body(factory.post("/x", data="[]", content_type="application/json"))

    payload = json_body(factory.post("/x", data='{"a": 1}', content_type="application/json"))
    assert payload == {"a": 1}


@pytest.mark.django_db
def test_html_csrf_failure_still_renders_page():
    client = Client(enforce_csrf_checks=True)
    response = client.post(reverse("accounts:login"), data={"username": "x", "password": "y"})
    assert response.status_code == 400
    assert response["Content-Type"].startswith("text/html")
    assert "درخواست تأیید نشد" in response.content.decode()


@pytest.mark.django_db
def test_api_csrf_failure_returns_json_403():
    client = Client(enforce_csrf_checks=True)
    response = client.post("/api/v1/goals/", data="{}", content_type="application/json")
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "csrf_failed"
