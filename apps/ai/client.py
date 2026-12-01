"""OpenAI-compatible chat client using only the standard library.

Tests monkeypatch ``_post_json`` so no network call ever runs in the suite.
Errors are mapped to Persian-facing codes; the API key and full base URL are
never included in an exception message.
"""
import json
import socket
import time
from urllib import error, request
from urllib.parse import urlsplit

from apps import netguard

from . import crypto
from .exceptions import AIError

MAX_RESPONSE_BYTES = 64 * 1024


class _NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_opener = request.build_opener(_NoRedirect())


def chat_url(base_url: str) -> str:
    base = (base_url or "").strip().rstrip("/")
    if base.endswith("/chat/completions"):
        return base
    return base + "/chat/completions"


def _post_json(url: str, api_key: str, payload: dict, timeout: int) -> tuple[dict, int]:
    host = urlsplit(url).hostname or ""
    if not netguard.host_resolves_public(host):
        raise AIError("ai_upstream_error", "آدرس سرویس هوش مصنوعی معتبر نیست.", status=502)
    body = json.dumps(payload).encode("utf-8")
    req = request.Request(
        url,
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "DeutschBot/1.0",
        },
    )
    started = time.monotonic()
    with _opener.open(req, timeout=timeout) as response:
        raw = response.read(MAX_RESPONSE_BYTES + 1)
    latency_ms = int((time.monotonic() - started) * 1000)
    if len(raw) > MAX_RESPONSE_BYTES:
        raise AIError("ai_bad_response", "پاسخ مدل بیش از حد بزرگ بود.", status=502)
    try:
        return json.loads(raw.decode("utf-8")), latency_ms
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise AIError("ai_bad_response", "پاسخ مدل JSON معتبر نبود.", status=502) from None


def chat(config, messages: list[dict], *, max_tokens: int = 700, temperature: float = 0.2) -> dict:
    if not config.base_url or not config.model:
        raise AIError("ai_unavailable", "آدرس یا مدل هوش مصنوعی تنظیم نشده است.", status=503)
    try:
        api_key = crypto.decrypt(config.encrypted_key)
    except Exception:
        raise AIError(
            "ai_key_unreadable",
            "کلید ذخیره‌شده قابل خواندن نیست؛ کلید را در تنظیمات دوباره وارد کن.",
            status=503,
        ) from None

    payload = {
        "model": config.model,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    try:
        data, latency_ms = _post_json(
            chat_url(config.base_url), api_key, payload, config.timeout_seconds
        )
    except error.HTTPError as exc:
        status = exc.code
        if status in (401, 403):
            raise AIError("ai_auth_failed", "کلید API پذیرفته نشد؛ آن را بررسی کن.", status=502) from None
        if status == 404:
            raise AIError("ai_model_not_found", "مدل یا مسیر API پیدا نشد.", status=502) from None
        if status == 429:
            raise AIError("ai_rate_limited", "سرویس هوش مصنوعی موقتاً محدود شده است.", status=429) from None
        raise AIError("ai_upstream_error", f"سرویس هوش مصنوعی خطا داد ({status}).", status=502) from None
    except (socket.timeout, TimeoutError):
        raise AIError("ai_timeout", "پاسخ هوش مصنوعی دیر رسید؛ دوباره تلاش کن.", status=504) from None
    except error.URLError as exc:
        if isinstance(exc.reason, (socket.timeout, TimeoutError)):
            raise AIError("ai_timeout", "پاسخ هوش مصنوعی دیر رسید؛ دوباره تلاش کن.", status=504) from None
        raise AIError("ai_upstream_error", "اتصال به سرویس هوش مصنوعی برقرار نشد.", status=502) from None
    except AIError:
        raise
    except Exception:
        raise AIError("ai_upstream_error", "درخواست هوش مصنوعی ناموفق بود.", status=502) from None

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError):
        raise AIError("ai_bad_response", "پاسخ مدل ساختار مورد انتظار را نداشت.", status=502) from None
    if not isinstance(content, str) or not content.strip():
        raise AIError("ai_bad_response", "پاسخ مدل خالی بود.", status=502)
    usage = data.get("usage") or {}
    return {
        "content": content.strip(),
        "latency_ms": latency_ms,
        "request_tokens": usage.get("prompt_tokens"),
        "response_tokens": usage.get("completion_tokens"),
        "model": data.get("model") or config.model,
    }


def base_host(base_url: str) -> str:
    try:
        return urlsplit(base_url).netloc
    except ValueError:
        return ""
