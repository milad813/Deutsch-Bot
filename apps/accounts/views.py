"""Account views: login/logout and honest error pages.

Public signup does not exist (spec 3.2, invite-only). Accounts are created
via the documented management command or Django Admin.
"""
import json
import logging

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.serializers.json import DjangoJSONEncoder
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET, require_POST

from apps.api.partials import partial_json, wants_partial

from . import reminders as reminder_services
from . import throttle
from .export import build_export
from .forms import LoginForm, PasswordResetRequestForm, SettingsForm
from .levels import normalize_level

logger = logging.getLogger(__name__)


def _safe_next_redirect(request):
    """Only same-host relative targets from ?next= are trusted; anything
    else (e.g. https://evil.com) falls back to today (open-redirect guard)."""
    candidate = request.GET.get("next", "")
    if candidate and url_has_allowed_host_and_scheme(
        candidate, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return candidate
    return None


@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect("curriculum:today")
    login_failed = False
    if request.method == "POST":
        identifier = throttle.identifier_for(request, username=request.POST.get("username", ""))
        policy = settings.LOGIN_THROTTLE
        if throttle.too_many("login", identifier, **policy):
            return render(
                request,
                "accounts/login.html",
                {"form": LoginForm(request), "login_failed": False, "throttled": True},
                status=429,
            )
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            throttle.clear("login", identifier)
            auth_login(request, user)
            return redirect(_safe_next_redirect(request) or "curriculum:today")
        throttle.record("login", identifier, window=policy["window"])
        login_failed = True
    else:
        form = LoginForm(request)
    return render(request, "accounts/login.html", {"form": form, "login_failed": login_failed})


@login_required
def onboarding(request):
    """First-run setup: goal, new-word budget and timezone in one step."""
    if request.user.has_onboarded:
        return redirect("curriculum:today")
    form = SettingsForm(instance=request.user)
    if request.method == "POST":
        if "skip" in request.POST:
            request.user.has_onboarded = True
            request.user.save(update_fields=["has_onboarded", "updated_at"])
            return redirect("curriculum:today")
        form = SettingsForm(request.POST, instance=request.user)
        if form.is_valid():
            user = form.save(commit=False)
            user.has_onboarded = True
            user.save()
            messages.success(request, "تنظیمات اولیه ذخیره شد. خوش آمدی!")
            return redirect("curriculum:today")
    return render(request, "accounts/onboarding.html", {"form": form})


def logout_view(request):
    if request.method == "POST":
        auth_logout(request)
        return redirect("curriculum:home")
    return redirect("curriculum:today")


@login_required
@require_POST
def switch_level(request):
    level = normalize_level(request.POST.get("level"))
    if level:
        request.user.preferred_level = level
        request.user.save(update_fields=["preferred_level", "updated_at"])
    next_url = request.POST.get("next", "")
    if next_url and url_has_allowed_host_and_scheme(
        next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        return redirect(next_url)
    return redirect("curriculum:today")


@login_required
def settings_view(request):
    form = SettingsForm(instance=request.user)
    if request.method == "POST":
        form = SettingsForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "تنظیمات ذخیره شد.")
            return redirect("settings")
    context = {
        "form": form,
        "push_public_key": settings.VAPID_PUBLIC_KEY if reminder_services.push_configured() else "",
    }
    if wants_partial(request):
        return partial_json(
            request,
            template="accounts/_settings_body.html",
            context=context,
            title="تنظیمات",
            nav_key="settings",
        )
    return render(request, "accounts/settings.html", context)


@login_required
def manage_view(request):
    if not request.user.can_edit_content:
        raise PermissionDenied
    return render(request, "manage/index.html", {"nav_key": "manage"})


class PasswordChangeView(auth_views.PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:password_change_done")


class PasswordChangeDoneView(auth_views.PasswordChangeDoneView):
    template_name = "accounts/password_done.html"


class PasswordResetRequestView(auth_views.PasswordResetView):
    """Anonymous reset requests are throttled per client IP and per email."""

    def post(self, request, *args, **kwargs):
        policy = settings.PASSWORD_RESET_THROTTLE
        email = (request.POST.get("email") or "").strip().lower()[:254]
        keys = [throttle.identifier_for(request)]
        if email:
            keys.append(f"email:{email}")
        if any(throttle.too_many("pwreset", key, **policy) for key in keys):
            return render(
                request,
                self.template_name,
                self.get_context_data(form=PasswordResetRequestForm(request.POST)),
                status=429,
            )
        for key in keys:
            throttle.record("pwreset", key, window=policy["window"])
        return super().post(request, *args, **kwargs)


@login_required
def export_data(request):
    payload = build_export(request.user)
    body = json.dumps(payload, cls=DjangoJSONEncoder, ensure_ascii=False, indent=2)
    response = HttpResponse(body, content_type="application/json; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="deutsch-bot-data.json"'
    response["Cache-Control"] = "private, no-store"
    return response


@require_GET
def healthz(request):
    """Liveness probe for the deployment healthcheck (no redirect, no auth).

    Lives here (not a new app) because it is infra plumbing, not domain logic.
    """
    from django.db import connection
    from django.http import JsonResponse

    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
    return JsonResponse({"status": "ok"})


def csrf_failure(request, reason=""):
    logger.info("csrf_failure user=%s reason=%s", getattr(request, "user", None), reason)
    if request.path.startswith("/api/"):
        from apps.api.responses import error_response

        return error_response("csrf_failed", "نشست شما منقضی شده؛ صفحه را تازه کن و دوباره تلاش کن.", status=403)
    return render(request, "errors/csrf_failure.html", status=400)


def permission_denied(request, exception=None):
    return render(request, "errors/forbidden.html", status=403)


def not_found(request, exception=None):
    # Ownership probes must not reveal existence (spec 25.2 / AC24).
    return render(request, "errors/not_found.html", status=404)


def server_error(request):
    return render(request, "errors/server_error.html", status=500)
