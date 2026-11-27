"""Request correlation and JSON-safe errors for ``/api/`` paths.

Non-API requests keep Django's normal exception handling (HTML 500 + debug
page); API clients always get the documented envelope.
"""
import logging
import uuid

from django.http import JsonResponse

from . import responses

logger = logging.getLogger("apps.api")


class ApiRequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        incoming = request.headers.get("X-Request-ID", "").strip()
        request.request_id = incoming[:64] if incoming else uuid.uuid4().hex
        token = responses.set_request_id(request.request_id)
        try:
            response = self.get_response(request)
        except Exception:
            if not request.path.startswith("/api/"):
                raise
            logger.exception("Unhandled API error request_id=%s path=%s", request.request_id, request.path)
            return JsonResponse(
                {
                    "ok": False,
                    "error": {
                        "code": "server_error",
                        "message_fa": "خطای غیرمنتظره رخ داد. دوباره تلاش کن.",
                        "field_errors": {},
                        "request_id": request.request_id,
                    },
                },
                status=500,
                headers={"X-Request-ID": request.request_id},
            )
        finally:
            responses.reset_request_id(token)
        response["X-Request-ID"] = request.request_id
        return response
