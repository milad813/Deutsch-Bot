"""Compose and resume a Starten Wir study session."""
from django.db import IntegrityError, transaction
from django.db.models import Prefetch
from django.urls import reverse
from django.utils import timezone

from apps.content.models import MediaAsset
from apps.curriculum.models import BeatType, Lesson, LessonBeat
from apps.exercises.models import Exercise, ExerciseRevision, LessonExercise
from apps.learning import services as base
from apps.learning.models import (
    ActivityKind,
    LearningSession,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.mistakes.models import ErrorInstance, ErrorStatus
from apps.reviews import services as review_services

MAX_NIGHT_WARMUP = 3


def _media_payload(refs: list[str]) -> dict:
    audios = []
    transcript_de = ""
    images = []
    for ref in refs or []:
        asset = MediaAsset.objects.filter(source_ref=ref).first()
        if asset is None or not asset.file:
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
                    "title_fa": base._exercise_title(revision),
                    "beat_key": beat.stable_key,
                    "retrieval": True,
                    "prior_night": beat.night.number,
                    "minutes": 2,
                },
            )
        )
        return order + 1
    return order


@transaction.atomic
def start_night_session(*, user, lesson, night_number: int):
    """Start (or resume) the night session; one open lesson session per lesson."""
    if not lesson.is_published:
        raise base.NotFoundError("این درس منتشر نشده است.")
    night = lesson.nights.filter(number=night_number).first()
    if night is None:
        raise base.NotFoundError("این شب برای درس تعریف نشده است.")
    existing = base.existing_open_session(user, lesson=lesson)
    if existing is not None:
        if existing.night_number and existing.night_number != night_number:
            raise base.ConflictError(
                f"جلسهٔ باز شب {existing.night_number} داری؛ اول آن را تمام یا لغو کن."
            )
        return existing, False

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
        existing = base.existing_open_session(user, lesson=lesson)
        if existing is None:
            raise
        return existing, False

    pending: list[SessionActivity] = []

    def add(order, kind, **kwargs):
        pending.append(SessionActivity(session=session, order=order, kind=kind, **kwargs))

    order = 0
    beats = list(night.beats.order_by("order"))
    sample = any(beat.payload.get("goethe_sample") for beat in beats)
    if not sample:
        order = _add_prior_night_retrieval(
            session=session, lesson=lesson, night_number=night_number, order=order, pending=pending
        )
        due = review_services.due_cards(user, limit=MAX_NIGHT_WARMUP)
        pool = base._lesson_sense_pool(lesson)
        for card in due:
            order = base._add_review_activity(session, card, order, pool=pool, buffer=pending)

    wrap_payload: dict = {}
    for beat in beats:
        payload = dict(beat.payload or {})
        payload.setdefault("schema_version", 1)
        payload["minutes"] = beat.estimated_minutes
        if payload.get("goethe_sample"):
            payload["sample_url"] = reverse("learning:goethe_sample")
        if beat.beat_type == BeatType.TEACH:
            payload.update(_media_payload(beat.media_refs))
            add(order, ActivityKind.TEACH_CARD, payload=payload)
            order += 1
        elif beat.beat_type == BeatType.INPUT:
            payload.update(_media_payload(beat.media_refs))
            add(order, ActivityKind.DIALOG_READING, payload=payload)
            order += 1
        elif beat.beat_type in {BeatType.DRILL, BeatType.PRODUCTION, BeatType.ASSESSMENT}:
            source = (beat.exercise_keys or [""])[0]
            exercise = Exercise.objects.filter(source=source).first() if source else None
            revision = exercise.published_revision if exercise else None
            if revision is None:
                continue
            kind = ActivityKind.ASSESSMENT_ITEM if beat.beat_type == BeatType.ASSESSMENT else ActivityKind.EXERCISE
            add(
                order,
                kind,
                exercise=exercise,
                revision=revision,
                payload={
                    **payload,
                    "title_fa": base._exercise_title(revision),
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
        "minutes": 3,
    }
    if wrap_payload.get("summary_fa"):
        summary_payload["body_fa"] = wrap_payload["summary_fa"]
    add(order, ActivityKind.SUMMARY, payload=summary_payload)

    SessionActivity.objects.bulk_create(pending)
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True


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


@transaction.atomic
def start_l1_l4_check(*, user):
    """A 15-item checkpoint after Lektion 1-4: listening, reading, grammar,
    vocabulary and one free-writing task. It runs as REVIEW so it never
    schedules lesson cards."""
    existing = base.existing_open_session(user)
    if existing is not None:
        return existing, False

    lessons = list(
        Lesson.objects.filter(
            status="published", unit__course__slug="starten-wir-a1", unit__order__lte=4
        ).order_by("unit__order")
    )
    if not lessons:
        raise base.NotFoundError("Lektion 1-4 پیدا نشد.")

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
        raise base.NotFoundError("آیتم ارزیابی برای Lektion 1-4 پیدا نشد.")

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REVIEW,
                state=SessionState.ACTIVE,
                time_budget_minutes=35,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = base.existing_open_session(user)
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
                    "title_fa": base._exercise_title(revision),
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


@transaction.atomic
def start_a1_exam(*, user):
    """A cumulative A1 check: one assessment item per published Lektion.

    Runs as a REVIEW session so it never schedules lesson cards; assessment
    results stay separate from practice counts (ADR-0005).
    """
    existing = base.existing_open_session(user)
    if existing is not None:
        return existing, False

    lessons = list(
        Lesson.objects.filter(status="published", unit__course__slug="starten-wir-a1")
        .order_by("unit__order")
    )
    if not lessons:
        raise base.NotFoundError("Lektionهای A1 پیدا نشد.")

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

    items = [
        item
        for category in ("listening", "reading", "grammar", "vocabulary", "writing")
        for item in buckets[category]
    ]
    if not items:
        raise base.NotFoundError("آیتم ارزیابی برای آزمون جامع پیدا نشد.")

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REVIEW,
                state=SessionState.ACTIVE,
                time_budget_minutes=60,
                started_at=now,
                last_active_at=now,
            )
    except IntegrityError:
        existing = base.existing_open_session(user)
        if existing is None:
            raise
        return existing, False

    pending: list[SessionActivity] = [
        SessionActivity(
            session=session,
            order=0,
            kind=ActivityKind.TEACH_CARD,
            payload={
                "schema_version": 1,
                "title_fa": "آزمون جامع A1",
                "title_de": "A1-Check",
                "body_fa": "شنیدن، خواندن، گرامر، واژگان و نوشتن. در حالت آزمون کمک AI و نمایش پاسخ وجود ندارد؛ نتیجه روی کارت‌های مرور یا دفترچهٔ اشتباهات اثری نمی‌گذارد.",
                "tip_fa": "بدون عجله پاسخ بده؛ هدف سنجش واقعی است، نه نمره.",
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
                    "title_fa": base._exercise_title(revision),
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
            payload={
                "schema_version": 1,
                "exam": True,
                "next_preview_fa": "نتیجهٔ مهارت‌ها را در خلاصه و ارزیابی ۳۰ روزه ببین.",
            },
        )
    )
    SessionActivity.objects.bulk_create(pending)
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True
