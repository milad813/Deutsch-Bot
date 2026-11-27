"""Compose the single 60-minute session for one Starten-Wir night (plan §3/§5)."""
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.content.models import MediaAsset
from apps.curriculum.models import BeatType, Lesson, LessonBeat
from apps.exercises.models import Exercise
from apps.learning import services as base
from apps.learning.models import (
    ActivityKind,
    LearningSession,
    SessionActivity,
    SessionMode,
    SessionState,
)
from apps.reviews import services as review_services

MAX_NIGHT_WARMUP = 5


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

    objectives = [
        row.objective.description_fa
        for row in lesson.lesson_objectives.select_related("objective").order_by("order")
    ]
    order = 0
    add(
        order,
        ActivityKind.OBJECTIVES_INTRO,
        payload={
            "schema_version": 1,
            "title_fa": night.title_fa,
            "title_de": night.title_de,
            "minutes": night.estimated_minutes,
            "night_number": night.number,
            "focus_fa": night.focus_fa,
            "objectives_fa": objectives,
            "summary_fa": night.summary_fa,
        },
    )
    order += 1

    due = review_services.due_cards(user, limit=MAX_NIGHT_WARMUP)
    pool = base._lesson_sense_pool(lesson)
    for card in due:
        order = base._add_review_activity(session, card, order, pool=pool, buffer=pending)

    for beat in night.beats.order_by("order"):
        payload = dict(beat.payload or {})
        if beat.beat_type == BeatType.TEACH:
            add(order, ActivityKind.TEACH_CARD, payload=payload)
            order += 1
        elif beat.beat_type == BeatType.INPUT:
            payload.update({"schema_version": 1, **_media_payload(beat.media_refs)})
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
                payload={"schema_version": 1, "title_fa": base._exercise_title(revision), "beat_key": beat.stable_key},
            )
            order += 1
        elif beat.beat_type == BeatType.WRAP:
            payload.update({
                "title_fa": payload.get("title_fa") or "جمع‌بندی شب",
                "body_fa": payload.get("body_fa") or payload.get("summary_fa", ""),
                "tip_fa": payload.get("tip_fa") or payload.get("next_preview_fa", ""),
            })
            add(order, ActivityKind.TEACH_CARD, payload=payload)
            order += 1

    wrap = night.beats.filter(beat_type=BeatType.WRAP).first()
    next_preview = (wrap.payload or {}).get("next_preview_fa", "") if wrap else ""
    add(
        order,
        ActivityKind.SUMMARY,
        payload={"schema_version": 1, "night_number": night.number, "next_preview_fa": next_preview},
    )

    SessionActivity.objects.bulk_create(pending)
    session.current_activity = pending[0]
    session.save(update_fields=["current_activity", "updated_at"])
    return session, True


A1_EXAM_SIZE = 12


@transaction.atomic
def start_a1_exam(*, user):
    """A cumulative A1 check: one assessment item per published Lektion.

    Runs as a REVIEW session so it never schedules lesson cards; assessment
    results stay separate from practice counts (ADR-0005).
    """
    existing = base.existing_open_session(user)
    if existing is not None:
        return existing, False

    lessons = (
        Lesson.objects.filter(status="published", unit__course__slug="starten-wir-a1")
        .order_by("unit__order")
    )
    items = []
    skill_cycle = ("reading", "grammar", "writing")
    for index, lesson in enumerate(lessons):
        target_skill = skill_cycle[index % len(skill_cycle)]
        candidates = []
        beats = (
            LessonBeat.objects.filter(
                night__lesson=lesson,
                beat_type__in=[BeatType.ASSESSMENT, BeatType.PRODUCTION],
            )
            .select_related("night")
            .order_by("night__number", "order")
        )
        for beat in beats:
            if beat.beat_type == BeatType.PRODUCTION and beat.night.number != 5:
                continue
            if not beat.exercise_keys:
                continue
            exercise = Exercise.objects.filter(source=beat.exercise_keys[0]).first()
            revision = exercise.published_revision if exercise else None
            if revision is not None:
                candidates.append((beat, exercise, revision, exercise.skill))
        if not candidates:
            continue
        chosen = next((c for c in candidates if c[3] == target_skill), candidates[0])
        items.append((lesson, *chosen))
        if len(items) >= A1_EXAM_SIZE:
            break
    if not items:
        raise base.NotFoundError("آیتم ارزیابی برای آزمون جامع پیدا نشد.")

    now = timezone.now()
    try:
        with transaction.atomic():
            session = LearningSession.objects.create(
                user=user,
                mode=SessionMode.REVIEW,
                state=SessionState.ACTIVE,
                time_budget_minutes=20,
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
                "body_fa": "۱۲ آیتم از پایان هر Lektion. در حالت آزمون کمک AI و نمایش پاسخ وجود ندارد؛ نتیجه روی کارت‌های مرور یا دفترچهٔ اشتباهات اثری نمی‌گذارد.",
                "tip_fa": "بدون عجله پاسخ بده؛ هدف سنجش واقعی است، نه نمره.",
            },
        )
    ]
    order = 1
    for lesson, beat, exercise, revision, _skill in items:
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
                    "beat_key": beat.stable_key,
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
