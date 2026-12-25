"""Session runner views — thin wrappers over the command services.

Every mutation is a POST (spec 21.3); GET renders the server snapshot only.
Ownership is enforced inside the services (AC24).
"""
import json
import uuid

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from apps.api.partials import partial_json, wants_partial
from apps.api.responses import error_response, ok_response
from apps.api.session_views import runner_start_response
from apps.ai import services as ai_services
from apps.content.media import study_assets
from apps.content.models import MediaAsset
from apps.curriculum.content.a1_self_study import GOETHE_SAMPLE
from apps.curriculum.levels import level_for_blueprint
from apps.curriculum.models import ContentStatus, Lesson, LessonNight
from apps.curriculum.selectors import starten_exam_available

from . import exam as exam_services
from . import services as learning_services
from . import tutor as tutor_services
from . import vocabulary_round
from .models import ExamRun, GoetheSampleResult, HomeworkCompletion, LearningSession, SessionMode, SessionState
from .services import ConflictError, NotFoundError, ServiceError, get_snapshot


@login_required
def runner(request, session_id):
    try:
        snapshot = get_snapshot(user=request.user, session_id=session_id)
    except NotFoundError:
        # Ownership probes stay indistinguishable from missing pages (AC24).
        raise Http404 from None
    # Fresh idempotency key per rendered form; duplicate submits with the
    # same key return the original evaluation (AC09).
    context = {
        "snapshot": snapshot,
        "idempotency_key": uuid.uuid4().hex,
        "ai_available": ai_services.available(),
        "vocabulary_round": vocabulary_round.package(request.user, snapshot),
    }
    if wants_partial(request):
        return partial_json(
            request, template="learning/_runner_body.html", context=context,
            title="جلسهٔ تمرین", nav_key="runner",
        )
    return render(request, "learning/runner.html", context)


def _runner_redirect(session_id):
    return redirect("learning:runner", session_id=session_id)


def _started(request, session_id, *, api, message=None):
    if api:
        return runner_start_response(request, session_id, message_fa=message)
    if message:
        messages.info(request, message)
    return _runner_redirect(session_id)


@login_required
@require_POST
def present(request, session_id, order):
    try:
        learning_services.present_activity(user=request.user, session_id=session_id, order=order)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def submit(request, session_id, order):
    presentation_id = request.POST.get("presentation_id", "")
    idempotency_key = request.POST.get("idempotency_key", "")
    answer_type = request.POST.get("answer_type", "text")
    if answer_type == "option":
        answer = {"type": "option", "option_id": request.POST.get("option_id", "")}
    elif answer_type == "tokens":
        fallback = request.POST.get("token_order_fallback")
        if fallback is not None:
            try:
                answer = learning_services.token_order_from_positions(
                    user=request.user,
                    session_id=session_id,
                    order=order,
                    presentation_id=presentation_id,
                    raw=fallback,
                )
            except ServiceError as exc:
                messages.error(request, exc.message_fa)
                return _runner_redirect(session_id)
        else:
            raw = request.POST.get("token_order", "")
            answer = {"type": "tokens", "order": [value.strip() for value in raw.split(",") if value.strip()]}
    else:
        answer = {"type": "text", "value": request.POST.get("answer", "")}
    help_flags = {
        "hint": request.POST.get("used_hint") == "1",
        "revealed": request.POST.get("reveal") == "1",
        "transcript_shown": request.POST.get("used_transcript") == "1",
    }
    try:
        learning_services.submit_attempt(
            user=request.user,
            session_id=session_id,
            order=order,
            presentation_id=presentation_id,
            idempotency_key=idempotency_key,
            answer=answer,
            help_flags=help_flags,
        )
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def hint(request, session_id, order):
    """Show the next authored hint (AC04) — recorded as flow, graded assisted."""
    try:
        learning_services.request_hint(user=request.user, session_id=session_id, order=order)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def observe(request, session_id, order):
    try:
        raw = request.POST.get("payload", "")
        payload = _parse_observe_payload(raw)
        learning_services.observe_activity(user=request.user, session_id=session_id, order=order, payload=payload)
    except (ServiceError, json.JSONDecodeError) as exc:
        messages.error(request, getattr(exc, "message_fa", "درخواست نامعتبر بود."))
    return _runner_redirect(session_id)


# Observation payloads are pure confirmation flags — anything else the client
# sends is dropped, never stored.
_OBSERVE_ALLOWED_KEYS = {"confirmed_ready"}
_OBSERVE_MAX_RAW_LEN = 200


def _parse_observe_payload(raw: str) -> dict:
    if not raw:
        return {}
    if len(raw) > _OBSERVE_MAX_RAW_LEN:
        return {}
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        return {}
    if not isinstance(payload, dict):
        return {}
    if set(payload) - _OBSERVE_ALLOWED_KEYS or not all(isinstance(v, bool) for v in payload.values()):
        return {}
    return payload


@login_required
@require_POST
def unavailable(request, session_id, order):
    try:
        learning_services.mark_unavailable(user=request.user, session_id=session_id, order=order)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def advance(request, session_id):
    try:
        raw_order = request.POST.get("expected_order", "")
        order = int(raw_order) if raw_order.isascii() and raw_order.isdecimal() and len(raw_order) < 8 else None
        activity = learning_services.advance(user=request.user, session_id=session_id, expected_order=order)
        if activity is not None and activity.session.mode == SessionMode.A1_COURSE:
            learning_services.prepare_activity(user=request.user, session_id=session_id, activity=activity)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def pause(request, session_id):
    try:
        learning_services.pause(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def resume(request, session_id):
    try:
        learning_services.resume(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def cancel(request, session_id):
    try:
        learning_services.cancel(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
        return _runner_redirect(session_id)
    messages.info(request, "جلسه لغو شد؛ کارهای انجام‌شده محفوظ ماند.")
    return redirect("curriculum:today")


@login_required
@require_POST
def finish(request, session_id):
    try:
        learning_services.finish(
            user=request.user, session_id=session_id, force=request.POST.get("force") == "1"
        )
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
def homework(request, slug, night_number, *, api=False):
    lesson = get_object_or_404(Lesson, slug=slug, status=ContentStatus.PUBLISHED)
    night = get_object_or_404(LessonNight, lesson=lesson, number=night_number)
    message = "تکلیف این شب ثبت شد؛ مرور فردا از همین‌جا ادامه پیدا می‌کند."
    if request.method == "POST":
        completion, _ = HomeworkCompletion.objects.update_or_create(
            user=request.user,
            lesson=lesson,
            night_number=night_number,
            defaults={"completed_at": timezone.now()},
        )
        if not api:
            messages.success(request, message)
            return redirect("learning:homework", slug=slug, night_number=night_number)
    else:
        completion = HomeworkCompletion.objects.filter(
            user=request.user, lesson=lesson, night_number=night_number
        ).first()

    tasks = night.homework or []
    media_refs = [task["media_ref"] for task in tasks if task.get("media_ref")]
    audio = {
        ref: asset.file.url
        for ref, asset in study_assets(request.user.pk, media_refs, kind=MediaAsset.Kind.AUDIO).items()
    }
    context = {
        "lesson": lesson,
        "night": night,
        "tasks": [{**task, "audio_url": audio.get(task.get("media_ref"), "")} for task in tasks],
        "completion": completion,
    }
    if api:
        return ok_response(
            message_fa=message, title="تکلیف شب", nav_key="courses",
            html=render_to_string("learning/_homework_body.html", context, request=request),
        )
    if wants_partial(request):
        return partial_json(
            request, template="learning/_homework_body.html", context=context,
            title="تکلیف شب", nav_key="courses",
        )
    return render(request, "learning/homework.html", context)


@login_required
@require_POST
def extra_practice(request, slug, night_number, *, api=False):
    lesson = get_object_or_404(Lesson, slug=slug, status=ContentStatus.PUBLISHED)
    try:
        session = tutor_services.start_extra_practice(user=request.user, lesson=lesson, night_number=night_number)
        if session.state == SessionState.ACTIVE:
            learning_services.prepare_activity(user=request.user, session_id=session.id,
                                               activity=session.current_activity, finalize=False)
    except ServiceError as exc:
        if api:
            return error_response(exc.code, exc.message_fa, status=exc.status)
        messages.warning(request, exc.message_fa)
        return redirect("curriculum:lesson_detail", slug=slug)
    return _started(request, session.id, api=api)


@login_required
@require_POST
def a1_exam_start(request, *, api=False, level="A1"):
    level = level.upper()
    if not starten_exam_available(request.user, level=level):
        message = f"آزمون جامع پس از تکمیل ۱۲ درس یا ۶۰ شب سطح {level} باز می‌شود."
        if api:
            return error_response("locked", message, status=409)
        messages.warning(request, message)
        return redirect("curriculum:course_path", level=level.lower())
    try:
        session, created = tutor_services.start_a1_exam(user=request.user, level=level)
    except ServiceError as exc:
        if api:
            return error_response(exc.code, exc.message_fa, status=exc.status)
        messages.error(request, exc.message_fa)
        return redirect("curriculum:course_path", level=level.lower())
    return _started(request, session.id, api=api, message=None if created else "یک جلسهٔ باز داشتی؛ همان را ادامه دادی.")


@login_required
@require_POST
def l1_l4_check_start(request, *, api=False, level="A1"):
    level = level.upper()
    if not starten_exam_available(request.user, through_unit=4, level=level):
        message = f"آزمون میان‌دوره پس از تکمیل چهار درس اول یا ۲۰ شب اول سطح {level} باز می‌شود."
        if api:
            return error_response("locked", message, status=409)
        messages.warning(request, message)
        return redirect("curriculum:course_path", level=level.lower())
    try:
        session, created = tutor_services.start_l1_l4_check(user=request.user, level=level)
    except ServiceError as exc:
        if api:
            return error_response(exc.code, exc.message_fa, status=exc.status)
        messages.error(request, exc.message_fa)
        return redirect("curriculum:course_path", level=level.lower())
    return _started(request, session.id, api=api, message=None if created else "یک جلسهٔ باز داشتی؛ همان را ادامه دادی.")


@login_required
def exam_result(request, run_id):
    run = ExamRun.objects.filter(pk=run_id, user=request.user).select_related("session").first()
    if run is None:
        raise Http404
    if run.status == ExamRun.Status.ACTIVE:
        return redirect("learning:runner", session_id=run.session_id)
    context = exam_services.result_context(run)
    level = level_for_blueprint(run.blueprint_key)
    if wants_partial(request):
        return partial_json(
            request, template="learning/_exam_result_body.html", context=context,
            title=f"کارنامهٔ مینی‌ماک {level}", nav_key="runner",
        )
    return render(request, "learning/exam_result.html", context)


@login_required
@require_POST
def exam_writing(request, run_id):
    run = ExamRun.objects.filter(pk=run_id, user=request.user).select_related("session").first()
    if run is None:
        raise Http404
    if run.status == ExamRun.Status.ACTIVE:
        return redirect("learning:runner", session_id=run.session_id)
    exam_services.apply_writing_form(run, request.POST)
    messages.success(request, "خودارزیابی نوشتن ثبت شد؛ نمرهٔ نوشتن به‌روز شد.")
    return redirect("learning:exam_result", run_id=run.id)


@login_required
@require_POST
def exam_expire(request, session_id):
    try:
        learning_services.expire_exam(user=request.user, session_id=session_id)
    except ServiceError as exc:
        messages.error(request, exc.message_fa)
    return _runner_redirect(session_id)


@login_required
@require_POST
def start_night(request, slug, night_number, *, api=False):
    lesson = get_object_or_404(Lesson, slug=slug, status=ContentStatus.PUBLISHED)
    try:
        session, created = tutor_services.start_night_session(
            user=request.user, lesson=lesson, night_number=night_number
        )
        if session.state == SessionState.ACTIVE:
            learning_services.prepare_activity(user=request.user, session_id=session.id,
                                               activity=session.current_activity, finalize=False)
    except ConflictError as exc:
        existing = LearningSession.objects.filter(
            user=request.user, lesson=lesson, mode=SessionMode.LESSON,
            state__in=[SessionState.ACTIVE, SessionState.PAUSED],
        ).first()
        if api:
            if existing is not None:
                return _started(request, existing.id, api=True, message=exc.message_fa)
            return error_response(exc.code, exc.message_fa, status=exc.status)
        messages.warning(request, exc.message_fa)
        return _runner_redirect(existing.id) if existing is not None else redirect("curriculum:lesson_detail", slug=slug)
    except ServiceError as exc:
        if api:
            return error_response(exc.code, exc.message_fa, status=exc.status)
        messages.error(request, exc.message_fa)
        return redirect("curriculum:today")
    return _started(request, session.id, api=api, message=None if created else "جلسهٔ باز همین شب را ادامه دادی.")


GOETHE_SKILL_LABELS = {
    "listening": "شنیدن", "reading": "خواندن",
    "writing": "نوشتن", "speaking": "گفتن",
}
EVERYDAY_TASKS = (
    ("introduction", "خودم را معرفی کردم و از طرف مقابل سؤال پرسیدم."),
    ("information", "اطلاعات لازم را از پیام، تابلو یا اعلان به دست آوردم."),
    ("transaction", "در یک موقعیت روزمره درخواست کردم یا به درخواست جواب دادم."),
    ("message", "به یک پیام یا دعوت کوتاه به آلمانی پاسخ دادم."),
)


class GoetheReceptiveForm(forms.Form):
    listening = forms.IntegerField(label="شنیدن", min_value=0, max_value=15, required=False)
    reading = forms.IntegerField(label="خواندن", min_value=0, max_value=15, required=False)


class GoetheProductiveForm(forms.Form):
    writing = forms.IntegerField(label="نوشتن", min_value=0, max_value=15, required=False)
    speaking = forms.IntegerField(label="گفتن", min_value=0, max_value=15, required=False)
    everyday_tasks = forms.MultipleChoiceField(
        label="کارهایی که مستقل انجام دادم",
        required=False,
        choices=EVERYDAY_TASKS,
        widget=forms.CheckboxSelectMultiple,
    )


@login_required
def goethe_sample(request):
    result = GoetheSampleResult.objects.filter(user=request.user).first()
    values = {skill: getattr(result, skill, None) for skill in GOETHE_SKILL_LABELS}
    values["everyday_tasks"] = result.everyday_tasks if result else []
    form_classes = {"1": GoetheReceptiveForm, "2": GoetheProductiveForm}
    sample_forms = {}
    submitted_part = request.POST.get("part") if request.method == "POST" else None
    if request.method == "POST" and submitted_part not in form_classes:
        return HttpResponseBadRequest("بخش نمونه مشخص نیست.")
    for part, form_class in form_classes.items():
        bound = request.POST if submitted_part == part else None
        form = sample_forms[part] = form_class(bound, initial=values, auto_id=f"part-{part}-%s")
        if form.is_bound and form.is_valid():
            GoetheSampleResult.objects.update_or_create(user=request.user, defaults=form.cleaned_data)
            messages.success(request, "نتیجهٔ این بخش ذخیره شد.")
            return redirect(f"{request.path}#part-{part}")
    context = {
        "sample_url": GOETHE_SAMPLE,
        "part_one": sample_forms["1"],
        "part_two": sample_forms["2"],
        "scores": [(label, values[skill]) for skill, label in GOETHE_SKILL_LABELS.items()],
    }
    if wants_partial(request):
        return partial_json(
            request, template="learning/_goethe_sample_body.html", context=context,
            title="نمونهٔ رسمی گوته", nav_key="sample",
        )
    return render(request, "learning/goethe_sample.html", context)
