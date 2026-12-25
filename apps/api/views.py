from urllib.parse import urlsplit

from django.conf import settings as django_settings
from django.template.loader import render_to_string
from django.urls import reverse
from django.views.decorators.csrf import csrf_protect

from apps import netguard
from apps.accounts import reminders as reminder_services
from apps.accounts.forms import SettingsForm
from apps.accounts.models import PushSubscription
from apps.curriculum.forms import DailyGoalForm
from apps.curriculum.selectors import (
    completed_lesson_ids,
    course_tree,
    lesson_detail_data,
    progress_data,
    today_data,
)
from apps.learning import services as learning_services
from apps.mistakes import services as mistake_services
from apps.mistakes.selectors import mistakes_data
from apps.reviews.models import ReviewDirection
from apps.reviews.selectors import review_queue_data

from .decorators import api_login_required, api_methods, json_body
from .responses import error_response, ok_response
from .session_views import runner_start_response


@api_methods("GET")
@api_login_required
def me(request):
    user = request.user
    return ok_response(
        {
            "username": user.username,
            "display_name": user.display_name,
            "timezone": user.timezone,
            "daily_goal_minutes": user.daily_goal_minutes,
            "daily_goal_new_words": user.daily_goal_new_words,
        }
    )


def _settings_data(user):
    return {
        "username": user.username,
        "display_name": user.display_name,
        "timezone": user.timezone,
        "daily_goal_minutes": user.daily_goal_minutes,
        "daily_goal_new_words": user.daily_goal_new_words,
        "tts_autoplay": user.tts_autoplay,
        "tts_voice_name": user.tts_voice_name,
        "tts_rate": user.tts_rate,
        "reminder_enabled": user.reminder_enabled,
        "reminder_time": user.reminder_time.strftime("%H:%M") if user.reminder_time else "",
        "reminder_consent": reminder_services.has_reminder_consent(user),
        "push_public_key": django_settings.VAPID_PUBLIC_KEY if reminder_services.push_configured() else "",
    }


@api_methods("POST")
@api_login_required
@csrf_protect
def reminder_subscribe(request):
    if not reminder_services.push_configured():
        return error_response("unavailable", "اعلان مرورگر روی این نصب تنظیم نشده است.", status=503)
    try:
        payload = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    if not reminder_services.has_reminder_consent(request.user):
        return error_response(
            "consent", "برای اعلان یادآور، ابتدا رضایت را در تنظیمات فعال کن.", status=422
        )
    endpoint = str(payload.get("endpoint") or "")[:1000]
    keys = payload.get("keys") if isinstance(payload.get("keys"), dict) else {}
    p256dh = str(keys.get("p256dh") or "")
    auth = str(keys.get("auth") or "")
    try:
        endpoint_host = urlsplit(endpoint).hostname or ""
    except ValueError:
        endpoint_host = ""
    if (
        not endpoint.startswith("https://")
        or not p256dh
        or not auth
        or not netguard.host_in_allowlist(endpoint_host, django_settings.PUSH_ENDPOINT_HOSTS)
        or not netguard.host_resolves_public(endpoint_host)
    ):
        return error_response("invalid", "اشتراک اعلان معتبر نیست.", status=422)
    existing = PushSubscription.objects.filter(endpoint=endpoint).first()
    if existing is not None and existing.user_id != request.user.id:
        return error_response("invalid", "این اشتراک اعلان قبلاً ثبت شده است.", status=422)
    PushSubscription.objects.update_or_create(
        endpoint=endpoint,
        defaults={
            "user": request.user,
            "p256dh": p256dh,
            "auth": auth,
            "revoked_at": None,
            "user_agent": (request.META.get("HTTP_USER_AGENT") or "")[:200],
        },
    )
    return ok_response({"subscribed": True}, message_fa="اعلان مرورگر فعال شد.")


@api_methods("POST")
@api_login_required
@csrf_protect
def reminder_unsubscribe(request):
    from django.utils import timezone

    try:
        payload = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    endpoint = str(payload.get("endpoint") or "")[:1000]
    PushSubscription.objects.filter(user=request.user, endpoint=endpoint).update(
        revoked_at=timezone.now()
    )
    return ok_response({"subscribed": False}, message_fa="اعلان مرورگر حذف شد.")


@api_methods("GET", "POST")
@api_login_required
def settings(request):
    if request.method == "GET":
        return ok_response(_settings_data(request.user))
    return _settings_update(request)


@csrf_protect
def _settings_update(request):
    try:
        payload = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    form = SettingsForm(payload, instance=request.user)
    if not form.is_valid():
        return error_response(
            "invalid",
            "تنظیمات معتبر نیست.",
            status=422,
            field_errors={key: [str(error) for error in errors] for key, errors in form.errors.items()},
        )
    form.save()
    return ok_response(
        _settings_data(request.user),
        message_fa="تنظیمات ذخیره شد.",
        redirect=reverse("settings"),
    )


@api_methods("POST")
@api_login_required
@csrf_protect
def goals(request):
    try:
        payload = json_body(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    form = DailyGoalForm(payload, instance=request.user)
    if not form.is_valid():
        return error_response(
            "invalid",
            "مقدار هدف معتبر نیست.",
            status=422,
            field_errors={key: [str(e) for e in errors] for key, errors in form.errors.items()},
        )
    form.save()
    return ok_response(
        {
            "daily_goal_minutes": request.user.daily_goal_minutes,
            "daily_goal_new_words": request.user.daily_goal_new_words,
        },
        message_fa="هدف روزانه به‌روزرسانی شد.",
        redirect=reverse("curriculum:progress"),
    )


@api_methods("GET")
@api_login_required
def today(request):
    from apps.accounts.levels import level_for_request
    from apps.curriculum.selectors import course_lessons as course_lessons_query
    from apps.learning import a1_course, next_action as next_action_service, pilot, pilot_flow
    from apps.learning.models import LearningSession, SessionMode

    data = today_data(request.user)
    active_session = data["active_session"]
    level = level_for_request(request)
    lessons = list(course_lessons_query(level).select_related("unit").order_by("unit__order"))
    if lessons:
        a1_course.progress(request.user, lessons)
        for lesson in lessons:
            if pilot.is_enabled(lesson):
                pilot_flow.progress_snapshot(request.user, lesson)
        open_sessions = list(LearningSession.objects.filter(
            user=request.user, mode=SessionMode.A1_COURSE,
            state__in=a1_course.OPEN, lesson__isnull=False,
        ).select_related("lesson__unit__course"))
        from apps.curriculum.views import resolve_today_action

        action = resolve_today_action(request, level, lessons, open_sessions, data.get("due_count", 0))
        data["next_action"] = action.as_dict()
    return ok_response(
        {
            "active_session": None
            if not active_session
            else {
                "id": str(active_session.id),
                "lesson_title_fa": active_session.lesson.title_fa if active_session.lesson else "مرور",
                "state": active_session.state,
            },
            "due_count": data["due_count"],
            "production_count": data["production_count"],
            "open_mistakes": data["open_mistakes"],
            "streak": data["streak"],
            "streak_active_today": data["streak_active_today"],
            "lessons": [
                {
                    "slug": lesson.slug,
                    "title_fa": lesson.title_fa,
                    "title_de": lesson.title_de,
                    "level": lesson.level,
                    "minutes": lesson.estimated_minutes,
                    "completed": lesson.id in data["completed_lesson_ids"],
                }
                for lesson in data["lessons"]
            ],
            "today": {key: data["today"][key] for key in ("attempts", "observations", "sessions")},
            "goals": data["goals"],
            "next_action": data.get("next_action"),
        }
    )


@api_methods("GET")
@api_login_required
def courses(request):
    payload = []
    completed = completed_lesson_ids(request.user)
    for course in course_tree():
        units = []
        for unit in course.units.all():
            lessons = [
                {
                    "slug": lesson.slug,
                    "title_fa": lesson.title_fa,
                    "title_de": lesson.title_de,
                    "minutes": lesson.estimated_minutes,
                    "published": lesson.is_published,
                    "completed": lesson.id in completed,
                }
                for lesson in unit.lessons.all()
                if lesson.is_published
            ]
            units.append({"title_fa": unit.title_fa, "lessons": lessons})
        payload.append({"slug": course.slug, "title_fa": course.title_fa, "level": course.level, "units": units})
    return ok_response({"courses": payload})


@api_methods("GET")
@api_login_required
def lesson_detail(request, slug):
    data = lesson_detail_data(request.user, slug)
    if data is None:
        return error_response("not_found", "درس پیدا نشد.", status=404)
    return ok_response(
        {
            "slug": data["lesson"].slug,
            "title_fa": data["lesson"].title_fa,
            "objectives": [objective.description_fa for objective in data["objectives"]],
            "key_vocab": data["key_vocab"],
            "structure": data["structure"],
            "existing_session_id": str(data["existing_session"].id) if data["existing_session"] else None,
        }
    )


@api_methods("GET")
@api_login_required
def progress(request):
    # Serialized as-is; dates are handled by DjangoJSONEncoder.
    return ok_response(progress_data(request.user))


def _review_item(item):
    """Queue item without the card object (and never an answer key)."""
    production = item["direction"] == ReviewDirection.PRODUCTION
    return {
        "id": item["id"],
        "direction": item["direction"],
        "direction_label": item["direction_label"],
        "meaning_fa": item["meaning_fa"],
        # base_form is the graded answer for production (Persian → German).
        "base_form": "" if production else item["base_form"],
    }


@api_methods("GET")
@api_login_required
def reviews(request):
    data = review_queue_data(request.user, request.GET.get("direction"))
    return ok_response(
        {
            "items": [_review_item(item) for item in data["items"]],
            "total_due": data["total_due"],
            "recognition_count": data["recognition_count"],
            "production_count": data["production_count"],
            "direction": data["direction"],
        }
    )


def _error_row(error):
    return {
        "id": str(error.id),
        "title_fa": error.title_fa,
        "error_type": error.error_type,
        "status": error.status,
        "user_answer": error.user_answer,
        "reference_answer": error.reference_answer,
        "note_fa": error.note_fa,
        "next_check_at": error.next_check_at,
        "last_seen_at": error.last_seen_at,
    }


@api_methods("GET")
@api_login_required
def mistakes(request):
    data = mistakes_data(request.user, request.GET.get("status"))
    return ok_response(
        {
            "active": [_error_row(error) for error in data["active"]],
            "resolved": [_error_row(error) for error in data["resolved"]],
            "status": data["status"],
            "counts": data["counts"],
        }
    )


@api_methods("POST")
@api_login_required
@csrf_protect
def reviews_start(request):
    try:
        session, created = learning_services.start_review_session(user=request.user)
    except learning_services.ServiceError as exc:
        return error_response(exc.code, exc.message_fa, status=exc.status)
    return runner_start_response(
        request, session.id, data={"created": created},
        message_fa="جلسهٔ مرور نیمه‌تمام را ادامه دادی." if not created else None,
    )


@api_methods("POST")
@api_login_required
@csrf_protect
def mistakes_practice(request):
    session, _ = mistake_services.start_remediation_session(request.user)
    if session is None:
        return ok_response({}, message_fa="فعلاً خطایی برای تمرین آماده نیست.")
    return runner_start_response(request, session.id)


def _mistake_action_payload(request):
    try:
        payload = json_body(request)
    except ValueError as exc:
        raise ValueError(str(exc)) from exc
    status = payload.get("status", "")
    note = payload.get("note", "")
    if not isinstance(status, str) or not isinstance(note, str) or len(note) > 1000:
        raise ValueError("دادهٔ اقدام نامعتبر است.")
    return status, note


def _mistakes_updated(request, status, message_fa):
    data = mistakes_data(request.user, status)
    html = render_to_string(
        "mistakes/_list_body.html",
        {
            "active": data["active"],
            "resolved": data["resolved"],
            "counts": data["counts"],
            "status": data["status"],
        },
        request=request,
    )
    return ok_response(
        {"status": data["status"], "counts": data["counts"]},
        message_fa=message_fa,
        html=html,
        title="دفترچهٔ اشتباهات",
        nav_key="mistakes",
    )


@api_methods("POST")
@api_login_required
@csrf_protect
def mistakes_archive(request, error_id):
    try:
        status, _ = _mistake_action_payload(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    error = mistake_services.archive(request.user, error_id)
    if error is None:
        return error_response("not_found", "این خطا پیدا نشد.", status=404)
    return _mistakes_updated(
        request,
        status,
        "خطا بایگانی شد؛ بایگانی با حل‌شدن فرق دارد و موفقیت حساب نمی‌شود.",
    )


@api_methods("POST")
@api_login_required
@csrf_protect
def mistakes_ignore(request, error_id):
    try:
        status, _ = _mistake_action_payload(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    error = mistake_services.archive(request.user, error_id, ignored=True)
    if error is None:
        return error_response("not_found", "این خطا پیدا نشد.", status=404)
    return _mistakes_updated(request, status, "این خطا نادیده گرفته شد.")


@api_methods("POST")
@api_login_required
@csrf_protect
def mistakes_report(request, error_id):
    try:
        status, note = _mistake_action_payload(request)
    except ValueError as exc:
        return error_response("invalid", str(exc), status=422)
    error = mistake_services.report_label(request.user, error_id, note=note)
    if error is None:
        return error_response("not_found", "این خطا پیدا نشد.", status=404)
    return _mistakes_updated(request, status, "گزارش ثبت شد؛ برچسب خطا بازبینی می‌شود.")
