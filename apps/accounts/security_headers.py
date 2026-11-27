"""Defense-in-depth response headers for server-rendered pages.

The UI has no external CDNs; the inline theme bootstrap in base.html needs
'unsafe-inline' for styles/scripts, so the policy is strict but not nonce-based
yet.
"""
from django.conf import settings


class SecurityHeadersMiddleware:
    CSP = (
        "default-src 'self'; "
        "img-src 'self' data:; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self' 'unsafe-inline'; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "base-uri 'self'; "
        "form-action 'self'; "
        "frame-ancestors 'none'"
    )
    PERMISSIONS = "camera=(), geolocation=(), microphone=(self)"

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)
        response.setdefault("Content-Security-Policy", self.CSP)
        response.setdefault("Permissions-Policy", self.PERMISSIONS)
        response.setdefault("Referrer-Policy", settings.SECURE_REFERRER_POLICY)
        return response
