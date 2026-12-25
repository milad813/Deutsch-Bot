"""Compose and resume a Starten Wir study session."""
import json

from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.urls import reverse
from django.utils import timezone

from apps.content.media import study_assets
from apps.content.models import MediaAsset
from apps.curriculum.content.a1_mobile import MOBILE_VERSION
from apps.curriculum.content.level_topics import final_speaking_for
from apps.curriculum.levels import get_profile
from apps.curriculum.models import BeatType, Lesson, LessonBeat
from apps.exercises.models import Exercise, ExerciseRevision, LessonExercise
from apps.learning import exam as exam_services
from apps.learning.models import (
    ActivityKind,
    ActivityState,
    LearningSession,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.learning.review_items import add_review_activity, lesson_sense_pool
from apps.learning.session_start import published_revision_map
from apps.learning.session_state import ConflictError, NotFoundError, existing_open_session, exercise_title
from apps.learning.study_goals import mobile_warmup_cards
from apps.mistakes.models import ErrorInstance, ErrorStatus
from apps.reviews import services as review_services

MAX_NIGHT_WARMUP = 3


def _media_payload(refs: list[str], assets: dict) -> dict:
    audios = []
    transcript_de = ""
    images = []
    for ref in refs or []:
        asset = assets.get(ref)
        if asset is None:
            continue
        if asset.kind == MediaAsset.Kind.AUDIO:
            audios.append({"url": asset.file.url, "book_ref": asset.book_ref})
            if not transcript_de and asset.transcript_de:
                transcript_de = asset.transcript_de
        elif asset.kind == MediaAsset.Kind.IMAGE:
            images.append({"source_ref": ref, "url": asset.file.url, "book_ref": asset.book_ref})
    return {
        "audio_url": audios[0]["url"] if audios else "",
        "audios": audios,
        "images": images,
        "transcript_de": transcript_de,
    }


def _add_prior_night_retrieval(*, session, lesson, night_number, order, pending):
    """Bring back an earlier phrase or rule, prioritizing recurring errors."""
    previous_lesson = lesson
    if night_number == 1:
        previous_session = (
            LearningSession.objects.filter(
                user_id=session.user_id,
                state=SessionState.COMPLETED,
                mode=SessionMode.LESSON,
                lesson__unit__course_id=lesson.unit.course_id,
                lesson__unit__order__lt=lesson.unit.order,
                night_number__isnull=False,
            ).order_by("-lesson__unit__order", "-night_number").first()
        )
        if previous_session is None:
            return order
        previous_lesson = previous_session.lesson
        night_number = previous_session.night_number + 1
    beats = list(
        LessonBeat.objects.filter(
            night__lesson=previous_lesson,
            night__number__lt=night_number,
            beat_type__in=[BeatType.DRILL, BeatType.PRODUCTION],
        )
        .select_related("night")
        .order_by("-night__number", "order")
    )
    sources = {beat.exercise_keys[0] for beat in beats if beat.exercise_keys}
    recurring = dict(ErrorInstance.objects.filter(
        user_id=session.user_id,
        source_key__in=[f"exercise:{source}" for source in sources],
        status__in=[ErrorStatus.OPEN, ErrorStatus.PRACTICING, ErrorStatus.AWAITING_DELAYED_CHECK],
        times_seen__gt=1,
    ).values_list("source_key", "times_seen"))
    beats.sort(key=lambda beat: recurring.get(f"exercise:{beat.exercise_keys[0]}", 0) if beat.exercise_keys else 0,
               reverse=True)
    revisions = ExerciseRevision.objects.filter(is_published=True).select_related("answer_policy").order_by("-revision_number")
    bank = {
        exercise.source: exercise for exercise in Exercise.objects.filter(
            source__in=sources, skill__in=["vocabulary", "grammar"],
        ).prefetch_related(Prefetch("revisions", queryset=revisions, to_attr="ready_revisions"))
    }
    for beat in beats:
        exercise = bank.get((beat.exercise_keys or [""])[0])
        revision = exercise.ready_revisions[0] if exercise and exercise.ready_revisions else None
        if revision is None or revision.answer_policy.payload.get("answer_kind") != "text":
            continue
        pending.append(
            SessionActivity(
                session=session,
                order=order,
                kind=ActivityKind.EXERCISE,
                exercise=exercise,
                revision=revision,
                payload={
                    "schema_version": 1,
                    "title_fa": exercise_title(revision),
                    "beat_key": beat.stable_key,
                    "retrieval": True,
                    "prior_night": beat.night.number,
                    "minutes": 2,
                },
            )
        )
        return order + 1
    return order


def _resume_night(session, night_number):
    if session.night_number and session.night_number != night_number:
        raise ConflictError(
            f"جلسهٔ باز شب {session.night_number} داری؛ اول آن را تمام یا لغو کن."
        )
    return session, False


@transaction.atomic
def start_night_session(*, user, lesson, night_number: int):
    """Start (or resume) the night session; one open lesson session per lesson."""
    if not lesson.is_published:
        raise NotFoundError("این درس منتشر نشده است.")
    night = lesson.nights.filter(number=night_number).first()
    if night is None:
        raise NotFoundError("این شب برای درس تعریف نشده است.")
    existing = existing_open_session(user, lesson=lesson)
    if existing is not None:
        return _resume_night(existing, night_number)
    beats = list(night.beats.order_by("order"))
    planned_words = set()
    planned_goals = set()
    for beat in beats:
        payload = beat.payload or {}
        planned_words.update(payload.get("study_words") or ())
        if payload.get("study_goal"):
            planned_goals.add(payload["study_goal"])
    mobile = any(beat.payload.get("mobile_version") for beat in beats)
    if mobile and night_number > 1:
        completed = set(LearningSession.objects.filter(
            user=user, lesson=lesson, mode=SessionMode.LESSON, state=SessionState.COMPLETED,
        ).values_list("night_number", flat=True))
        prior = set(lesson.nights.filter(number__lt=night_number).values_list("number", flat=True))
        if not prior <= completed and night_number not in completed:
            raise ConflictError("برای این شب ابتدا شب‌های قبلی همین درس را تمام کن.")

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                lesson=lesson,
                mode=SessionMode.LESSON,
                state=SessionState.ACTIVE,
                night_number=night_number,
                time_budget_minutes=night.estimated_minutes,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = existing_open_session(user, lesson=lesson)
        if existing is None:
            raise
        return _resume_night(existing, night_number)

    pending: list[SessionActivity] = []

    def add(order, kind, **kwargs):
        pending.append(SessionActivity(session=session, order=order, kind=kind, **kwargs))

    order = 0
    assets = study_assets(user.pk, {ref for beat in beats for ref in (beat.media_refs or [])})
    exercise_keys = {beat.exercise_keys[0] for beat in beats if beat.exercise_keys}
    exercises = {}
    for exercise in Exercise.objects.filter(source__in=exercise_keys).order_by("kind", "created_at", "pk"):
        exercises.setdefault(exercise.source, exercise)
    revisions = published_revision_map(exercises.values())
    sample = any(beat.payload.get("goethe_sample") for beat in beats)
    if mobile:
        for card in mobile_warmup_cards(
            user, limit=5, exclude_words=planned_words, exclude_goals=planned_goals,
        ):
            order = add_review_activity(session, card, order, buffer=pending)
    elif not sample:
        order = _add_prior_night_retrieval(
            session=session, lesson=lesson, night_number=night_number, order=order, pending=pending
        )
        due = review_services.due_cards_for_session(user, limit=MAX_NIGHT_WARMUP)
        pool = lesson_sense_pool(lesson)
        for card in due:
            order = add_review_activity(session, card, order, pool=pool, buffer=pending)

    wrap_payload: dict = {}
    seen_prompts = set()
    for beat in beats:
        payload = dict(beat.payload or {})
        payload.setdefault("schema_version", 1)
        payload["minutes"] = beat.estimated_minutes
        if payload.get("goethe_sample"):
            payload["sample_url"] = reverse("learning:goethe_sample")
        if beat.beat_type == BeatType.TEACH:
            payload.update(_media_payload(beat.media_refs, assets))
            add(order, ActivityKind.TEACH_CARD, payload=payload)
            order += 1
        elif beat.beat_type == BeatType.INPUT:
            payload.update(_media_payload(beat.media_refs, assets))
            add(order, ActivityKind.DIALOG_READING, payload=payload)
            order += 1
        elif beat.beat_type in {BeatType.DRILL, BeatType.PRODUCTION, BeatType.ASSESSMENT}:
            source = (beat.exercise_keys or [""])[0]
            exercise = exercises.get(source)
            revision = revisions.get(exercise.pk) if exercise is not None else None
            if revision is None:
                continue
            prompt_fingerprint = (exercise.kind, json.dumps(revision.prompt, sort_keys=True, default=str))
            if prompt_fingerprint in seen_prompts:
                continue
            seen_prompts.add(prompt_fingerprint)
            kind = ActivityKind.ASSESSMENT_ITEM if beat.beat_type == BeatType.ASSESSMENT else ActivityKind.EXERCISE
            add(
                order,
                kind,
                exercise=exercise,
                revision=revision,
                payload={
                    **payload,
                    "title_fa": exercise_title(revision),
                    "beat_key": beat.stable_key,
                },
            )
            order += 1
        elif beat.beat_type == BeatType.WRAP:
            wrap_payload = payload

    summary_payload = {
        "schema_version": 1,
        "night_number": night.number,
        "lesson_title_fa": lesson.title_fa,
        "night_title_fa": night.title_fa,
        "next_preview_fa": wrap_payload.get("next_preview_fa", ""),
        "minutes": 2 if mobile else 3,
        "mobile_version": MOBILE_VERSION if mobile else None,
    }
    if wrap_payload.get("summary_fa"):
        summary_payload["body_fa"] = wrap_payload["summary_fa"]
    add(order, ActivityKind.SUMMARY, payload=summary_payload)

    SessionActivity.objects.bulk_create(pending)
    session.current_activity = next(row for row in pending if row.state != ActivityState.UNAVAILABLE)
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True


@transaction.atomic
def start_extra_practice(*, user, lesson, night_number):
    session_filter = {
        "user": user, "lesson": lesson, "night_number": night_number, "mode": SessionMode.PRACTICE,
    }
    open_sessions = LearningSession.objects.filter(
        **session_filter, state__in=[SessionState.ACTIVE, SessionState.PAUSED],
    )
    existing = open_sessions.first()
    if existing:
        return existing
    taught = SessionActivity.objects.filter(
        session__user=user, session__lesson=lesson, session__night_number=night_number,
        session__mode=SessionMode.LESSON, kind=ActivityKind.TEACH_CARD, state=ActivityState.COMPLETED,
    ).values_list("payload", flat=True)
    keys = list(dict.fromkeys(key for payload in taught for key in payload.get("extra_practice", [])))
    if not keys:
        raise ConflictError("تمرین بیشتر پس از دیدن آموزش همین شب باز می‌شود.")
    profile = get_profile(lesson.level or "A1")
    exercises = {exercise.source: exercise for exercise in Exercise.objects.filter(
        source__in=[f"{profile.source_prefix}:{key}" for key in keys],
    )}
    revisions = published_revision_map(exercises.values())
    ordered = [exercises.get(f"{profile.source_prefix}:{key}") for key in keys]
    available = [(item, revisions[item.id]) for item in ordered
                 if item and item.id in revisions and not revisions[item.id].is_suspended]
    if not available:
        raise NotFoundError("تمرین بیشتری برای این شب پیدا نشد.")
    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                **session_filter, state=SessionState.ACTIVE, time_budget_minutes=5,
                started_at=now, last_active_at=now,
            )
    except IntegrityError:
        existing = open_sessions.first()
        if existing is None:
            raise
        return existing
    activities = [
        SessionActivity(session=session, kind=ActivityKind.EXERCISE, order=order,
                        exercise=exercise, revision=revision, payload={"minutes": 1})
        for order, (exercise, revision) in enumerate(available)
    ]
    activities.append(SessionActivity(session=session, kind=ActivityKind.SUMMARY, order=len(activities)))
    SessionActivity.objects.bulk_create(activities)
    session.current_activity = activities[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session


def _pick_readiness_item(lesson, *, kind=None, skill=None, stage=None, predicate=None, used=None):
    used = used if used is not None else set()
    qs = Exercise.objects.filter(lesson_links__lesson=lesson)
    if kind is not None:
        qs = qs.filter(kind=kind)
    if skill is not None:
        qs = qs.filter(skill=skill)
    if stage is not None:
        qs = qs.filter(lesson_links__stage=stage)
    for exercise in qs.distinct().order_by("source"):
        if exercise.source in used:
            continue
        revision = exercise.published_revision
        if revision is None or revision.is_suspended:
            continue
        if predicate is not None and not predicate(revision):
            continue
        used.add(exercise.source)
        return exercise, revision
    return None


def _resume_assessment(user, level, kind):
    existing = existing_open_session(user)
    if existing is None:
        return None

    key = f"course-{kind}:{level}"
    matches = existing.study_key == key
    if existing.mode == SessionMode.REVIEW and not existing.study_key:
        intro = existing.activities.filter(order=0).values_list("payload__title_de", flat=True).first()
        if kind == "exam":
            matches = intro in {f"{level} Mini-Mock", f"{level}-Check"}
        elif intro == "Checkpoint 1–4":
            lesson_slug = existing.activities.filter(kind=ActivityKind.ASSESSMENT_ITEM).order_by("order").values_list(
                "payload__lesson_ref", flat=True,
            ).first()
            matches = Lesson.objects.filter(slug=lesson_slug, unit__course__slug=get_profile(level).course_slug).exists()

    if not matches:
        raise ConflictError("یک جلسهٔ باز داری؛ اول آن را تمام یا لغو کن.")
    if existing.state == SessionState.PAUSED:
        from apps.learning.services import resume

        resume(user=user, session_id=existing.pk)
        existing.refresh_from_db()
    return existing


@transaction.atomic
def start_l1_l4_check(*, user, level="A1"):
    """A 15-item checkpoint after Lektion 1-4: listening, reading, grammar,
    vocabulary and one free-writing task. It runs as REVIEW so it never
    schedules lesson cards."""
    existing = _resume_assessment(user, level, "check")
    if existing is not None:
        return existing, False

    lessons = list(
        Lesson.objects.filter(
            status="published", unit__course__slug=get_profile(level).course_slug, unit__order__lte=4
        ).order_by("unit__order")
    )
    if not lessons:
        raise NotFoundError("Lektion 1-4 پیدا نشد.")

    used: set[str] = set()
    items = []
    for lesson in lessons:
        listening = _pick_readiness_item(
            lesson,
            kind="listening_choice",
            used=used,
            predicate=lambda revision: bool(
                revision.prompt.get("media_ref")
                or len(str(revision.prompt.get("audio_de") or "").split()) > 2
            ),
        )
        reading = _pick_readiness_item(
            lesson,
            kind="reading_question",
            stage=LessonExercise.Stage.ASSESSMENT,
            used=used,
            predicate=lambda revision: bool(revision.prompt.get("text_de")),
        )
        grammar = _pick_readiness_item(
            lesson,
            skill="grammar",
            stage=LessonExercise.Stage.ASSESSMENT,
            used=used,
        )
        vocabulary = _pick_readiness_item(
            lesson,
            skill="vocabulary",
            stage=LessonExercise.Stage.ASSESSMENT,
            used=used,
        ) or _pick_readiness_item(lesson, skill="vocabulary", used=used)
        for picked in (listening, reading, grammar, vocabulary):
            if picked is not None:
                items.append((lesson, *picked))
    writing = None
    for lesson in lessons:
        writing = _pick_readiness_item(lesson, kind="free_writing", used=used)
        if writing is not None:
            items.append((lesson, *writing))
            break
    if not items:
        raise NotFoundError("آیتم ارزیابی برای Lektion 1-4 پیدا نشد.")

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REVIEW,
                state=SessionState.ACTIVE,
                study_key=f"course-check:{level}",
                study_title=f"آزمون میان‌دورهٔ {level}",
                time_budget_minutes=35,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = _resume_assessment(user, level, "check")
        if existing is None:
            raise
        return existing, False

    pending = [
        SessionActivity(
            session=session,
            order=0,
            kind=ActivityKind.TEACH_CARD,
            payload={
                "schema_version": 1,
                "title_fa": "ارزیابی Lektion 1-4",
                "title_de": "Checkpoint 1–4",
                "body_fa": "شنیدن، خواندن، گرامر، واژگان و یک نوشتن کوتاه. در حالت آزمون راهنما و نمایش پاسخ وجود ندارد؛ نتیجه روی کارت‌های مرور یا دفترچهٔ اشتباهات اثری نمی‌گذارد.",
                "tip_fa": "بدون عجله پاسخ بده؛ هدف سنجش واقعی است.",
            },
        )
    ]
    order = 1
    for lesson, exercise, revision in items:
        pending.append(
            SessionActivity(
                session=session,
                order=order,
                kind=ActivityKind.ASSESSMENT_ITEM,
                exercise=exercise,
                revision=revision,
                payload={
                    "schema_version": 1,
                    "title_fa": exercise_title(revision),
                    "exam": True,
                    "lesson_ref": lesson.slug,
                },
            )
        )
        order += 1
    pending.append(
        SessionActivity(
            session=session,
            order=order,
            kind=ActivityKind.SUMMARY,
            payload={"schema_version": 1, "exam": True, "next_preview_fa": "نتیجهٔ مهارت‌ها را ببین."},
        )
    )
    SessionActivity.objects.bulk_create(pending)
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True


def _legacy_a1_exam_items(lessons):
    used: set[str] = set()
    buckets: dict[str, list] = {
        "listening": [], "reading": [], "grammar": [], "vocabulary": [], "writing": []
    }
    for lesson in lessons:
        listening = _pick_readiness_item(lesson, kind="listening_choice", used=used)
        if listening is not None:
            buckets["listening"].append((lesson, *listening))
        reading = _pick_readiness_item(
            lesson,
            kind="reading_question",
            used=used,
            predicate=lambda revision: bool(revision.prompt.get("text_de")),
        )
        if reading is not None:
            buckets["reading"].append((lesson, *reading))
    for lesson in lessons[:8]:
        grammar = _pick_readiness_item(
            lesson, skill="grammar", stage=LessonExercise.Stage.ASSESSMENT, used=used
        )
        if grammar is not None:
            buckets["grammar"].append((lesson, *grammar))
    for lesson in lessons[:4]:
        vocabulary = _pick_readiness_item(
            lesson, skill="vocabulary", stage=LessonExercise.Stage.ASSESSMENT, used=used
        ) or _pick_readiness_item(lesson, skill="vocabulary", used=used)
        if vocabulary is not None:
            buckets["vocabulary"].append((lesson, *vocabulary))
    for lesson in lessons:
        writing = _pick_readiness_item(lesson, kind="free_writing", used=used)
        if writing is not None:
            buckets["writing"].append((lesson, *writing))
            break

    return [
        item
        for category in ("listening", "reading", "grammar", "vocabulary", "writing")
        for item in buckets[category]
    ]


@transaction.atomic
def start_a1_exam(*, user, level="A1"):
    """Start the timed A1 mini-mock; only one open flow session at a time."""
    existing = _resume_assessment(user, level, "exam")
    if existing is not None:
        return existing, False

    lessons = list(
        Lesson.objects.filter(status="published", unit__course__slug=get_profile(level).course_slug)
        .select_related("unit")
        .order_by("unit__order")
    )
    if not lessons:
        raise NotFoundError(f"Lektionهای {level} پیدا نشد.")
    plan = exam_services.build_mini_mock(user, lessons, level)
    legacy_items = [] if plan is not None else _legacy_a1_exam_items(lessons)
    if plan is None and not legacy_items:
        raise NotFoundError("آیتم ارزیابی برای آزمون جامع پیدا نشد.")

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REVIEW,
                state=SessionState.ACTIVE,
                study_key=f"course-exam:{level}",
                study_title=f"آزمون پایانی {level}",
                time_budget_minutes=exam_services.RUN_MINUTES,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = _resume_assessment(user, level, "exam")
        if existing is None:
            raise
        return existing, False

    if plan is None:
        intro_body = "شنیدن، خواندن، گرامر، واژگان و نوشتن؛ پاسخ‌ها در جمع‌بندی نمایش داده می‌شوند."
    else:
        counts = {row["key"]: len(row["items"]) for row in plan["sections"]}
        intro_body = (
            f"مینی‌ماک {level} — نه آزمون رسمی گوته. هر بخش زمان‌سنج جدا دارد: "
            f"شنیدن {counts.get('hoeren', 0)} آیتم، خواندن {counts.get('lesen', 0)} آیتم، "
            f"نوشتن {counts.get('schreiben', 0)} تکلیف. پاسخ‌ها فقط در پایان باز می‌شوند."
        )
    pending: list[SessionActivity] = [
        SessionActivity(
            session=session,
            order=0,
            kind=ActivityKind.TEACH_CARD,
            payload={
                "schema_version": 1,
                "title_fa": f"مینی‌ماک {level}" if plan is not None else f"آزمون جامع {level}",
                "title_de": f"{level} Mini-Mock" if plan is not None else f"{level}-Check",
                "body_fa": intro_body,
                "tip_fa": "بدون عجله پاسخ بده؛ هدف سنجش واقعی است، نه نمره.",
            },
        )
    ]
    order = 1

    def add_item(lesson, exercise, revision, section_key=None):
        nonlocal order
        payload = {
            "schema_version": 1,
            "title_fa": exercise_title(revision),
            "exam": True,
            "lesson_ref": lesson.slug,
        }
        if section_key:
            payload["exam_section"] = section_key
        pending.append(
            SessionActivity(
                session=session, order=order, kind=ActivityKind.ASSESSMENT_ITEM,
                exercise=exercise, revision=revision, payload=payload,
            )
        )
        order += 1

    if plan is None:
        for lesson, exercise, revision in legacy_items:
            add_item(lesson, exercise, revision)
    else:
        for row in plan["sections"]:
            for lesson, exercise, revision in row["items"]:
                add_item(lesson, exercise, revision, row["key"])
        pending.append(
            SessionActivity(
                session=session, order=order, kind=ActivityKind.DIALOG_READING,
                payload={**final_speaking_for(level), "minutes": 5, "exam_speaking": True, "exam_section": "sprechen"},
            )
        )
        order += 1
    pending.append(
        SessionActivity(
            session=session,
            order=order,
            kind=ActivityKind.SUMMARY,
            payload={
                "schema_version": 1,
                "exam": True,
                "next_preview_fa": "کارنامه و پاسخ‌ها را در صفحهٔ نتیجه ببین.",
            },
        )
    )
    SessionActivity.objects.bulk_create(pending)
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    if plan is not None:
        exam_services.create_exam_run(session, plan, now)
    return session, True
