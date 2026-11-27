import contextvars
import uuid

from django.http import JsonResponse

_request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar("api_request_id", default="")


def set_request_id(value: str):
    return _request_id_var.set(value)


def reset_request_id(token) -> None:
    _request_id_var.reset(token)


def _request_id():
    return _request_id_var.get() or uuid.uuid4().hex


def ok_response(data=None, *, message_fa=None, redirect=None, html=None, title=None, nav_key=None, status=200):
    return JsonResponse(
        {
            "ok": True,
            "data": data or {},
            "message_fa": message_fa,
            "redirect": redirect,
            "ui": {"html": html, "title": title, "nav_key": nav_key},
        },
        status=status,
    )


def error_response(code, message_fa, *, status=400, field_errors=None):
    return JsonResponse(
        {
            "ok": False,
            "error": {
                "code": code,
                "message_fa": message_fa,
                "field_errors": field_errors or {},
                "request_id": _request_id(),
            },
        },
        status=status,
    )
