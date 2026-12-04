"""A1 goal practice and delayed checks, using the existing review ledger."""
from datetime import timedelta

from django.conf import settings
from django.db.models import Count
from django.utils import timezone

from apps.content.models import VocabularyEntry
from apps.curriculum.levels import get_profile
from apps.curriculum.models import LearningObjective
from apps.exercises.models import Exercise
from apps.learning.models import ActivityKind, ActivityState, SessionActivity, SessionMode
from apps.mistakes.models import ErrorInstance, ErrorStatus
from apps.reviews import fsrs_adapter
from apps.reviews.models import ReviewCard, ReviewCardState, ReviewDirection, ReviewTargetType

MILESTONES = {"retention_7d": 7, "retention_30d": 30}


def ensure_study_cards(user, lesson, teaching, *, now):
    from apps.reviews.services import _create_cards

    goals = {activity.payload["study_goal"] for activity in teaching}
    words = {row["word"] for activity in teaching for row in activity.payload["vocab_examples"]}
    candidates = {word.partition(" ")[2] if word.startswith(("der ", "die ", "das ")) else word for word in words}
    entries = VocabularyEntry.objects.filter(
        chapter__order=lesson.unit.order, chapter__book__slug=lesson.unit.course.slug,
        german__in=candidates, is_active=True,
    )
    targets = [
        (ReviewTargetType.SENSE, entry.sense_id) if entry.sense_id else (ReviewTargetType.PHRASE, entry.phrase_id)
        for entry in entries if entry.spoken_german in words
    ]
    count = _create_cards(user, targets, now=now, limit=None, start_now=False)
    for objective in LearningObjective.objects.filter(code__in=goals):
        schedules = {"grammar": 1, **MILESTONES}
        for skill, days in schedules.items():
            _, created = ReviewCard.objects.get_or_create(
                user=user, target_type=ReviewTargetType.OBJECTIVE, target_id=objective.id,
                direction=ReviewDirection.PRODUCTION, skill=skill,
                defaults={"due_at": now + timedelta(days=days), "algorithm": fsrs_adapter.ALGORITHM,
                          "algorithm_version": settings.REVIEW_SCHEDULER_POLICY["version"]},
            )
            count += int(created)
    return count


def goal_review_exercise(card):
    objective = LearningObjective.objects.filter(pk=card.target_id).first()
    if objective is None or not objective.code.startswith(("a1-mobile-", "a2-mobile-")):
        return None
    prefix = get_profile(objective.code[:2].upper()).source_prefix
    if card.skill == "retention_7d":
        suffix = "recall-7d"
    elif card.skill == "retention_30d":
        suffix = "recall-30d"
    else:
        suffix = "extra-build" if card.events.count() % 2 == 0 else "extra-recall"
    exercise = Exercise.objects.filter(source=f"{prefix}:{objective.code}-{suffix}").first()
    if exercise is None:
        return None
    revision = exercise.published_revision
    if revision is None or revision.is_suspended:
        return None
    return exercise, revision


def add_goal_review(session, card, order, buffer):
    pair = goal_review_exercise(card)
    if pair is None:
        return order
    exercise, revision = pair
    buffer.append(SessionActivity(
        session=session, order=order, kind=ActivityKind.EXERCISE,
        exercise=exercise, revision=revision, card=card,
        payload={"retrieval": True, "retention_days": MILESTONES.get(card.skill), "minutes": 1},
    ))
    return order + 1


def mobile_warmup_cards(user, *, limit, exclude_words=(), exclude_goals=()):
    from apps.reviews import services

    exclude_words = set(exclude_words)
    exclude_goals = set(exclude_goals)
    observed = SessionActivity.objects.filter(
        session__user=user, session__mode=SessionMode.LESSON,
        kind=ActivityKind.TEACH_CARD, state=ActivityState.COMPLETED,
        payload__has_key="study_goal",
    ).values_list("payload", flat=True)
    words, goals = set(), set()
    for payload in observed:
        words.update(payload["study_words"])
        goals.add(payload["study_goal"])
    objective_codes = dict(LearningObjective.objects.filter(code__in=goals).values_list("pk", "code"))
    cards = list(services.due_cards(user).annotate(previous_reviews=Count("events")))
    details = services.review_target_details(cards)
    recurrent = set(ErrorInstance.objects.filter(
        user=user, times_seen__gt=1,
        status__in=[ErrorStatus.OPEN, ErrorStatus.PRACTICING, ErrorStatus.AWAITING_DELAYED_CHECK],
    ).values_list("source_key", flat=True))
    eligible = []
    for card in cards:
        if card.target_type == ReviewTargetType.OBJECTIVE:
            goal = objective_codes.get(card.target_id)
            if goal and goal not in exclude_goals:
                prefix = get_profile(goal[:2].upper()).source_prefix
                priority = 0 if card.skill in MILESTONES else 1 if any(
                    key.startswith(f"exercise:{prefix}:{goal}-") for key in recurrent
                ) else 2
                eligible.append((priority, card))
        elif details.get(card.id, {}).get("speak_text") in words - exclude_words:
            eligible.append((3, card))
    eligible.sort(key=lambda row: (row[0], row[1].due_at))
    selected = []
    seen_targets = set()
    used_typing = False
    for _, card in eligible:
        target = (card.target_type, card.target_id)
        if target in seen_targets:
            continue
        needs_typing = (
            card.skill == "retention_7d" or card.skill == "grammar" and card.previous_reviews % 2 == 1
            if card.target_type == ReviewTargetType.OBJECTIVE
            else card.direction == ReviewDirection.PRODUCTION
        )
        if needs_typing and used_typing:
            continue
        selected.append(card)
        seen_targets.add(target)
        used_typing |= needs_typing
        if len(selected) == limit:
            break
    return selected


def append_repair(session, activity):
    if not activity.revision_id or activity.payload.get("repair"):
        return
    goal = activity.revision.prompt.get("study_goal")
    if (
        not goal or session.mode != SessionMode.LESSON or activity.card_id
        or session.activities.filter(payload__repair=goal).exists()
        or activity.revision.prompt.get("practice_format") in {"writing", "comprehension"}
    ):
        return
    prefix = get_profile(goal[:2].upper()).source_prefix
    exercise = Exercise.objects.filter(source=f"{prefix}:{goal}-extra-build").first()
    revision = exercise.published_revision if exercise else None
    summary = session.activities.filter(kind=ActivityKind.SUMMARY).first()
    if revision is None or revision.is_suspended or summary is None:
        return
    recent_ids = set(session.activities.filter(
        kind=ActivityKind.EXERCISE, order__lt=summary.order,
    ).order_by("-order")[:2].values_list("revision_id", flat=True))
    if revision.pk in recent_ids:
        return
    order = summary.order
    summary.order += 1
    summary.save(update_fields=["order"])
    SessionActivity.objects.create(
        session=session, order=order, kind=ActivityKind.EXERCISE,
        exercise=exercise, revision=revision, payload={"repair": goal, "minutes": 1},
    )


def complete_card_attempt(card_id, result, *, attempt, now=None):
    from apps.reviews import services

    card = ReviewCard.objects.select_for_update().get(pk=card_id)
    if card.state == ReviewCardState.SUSPENDED:
        return
    services.apply_result(card, result, attempt=attempt, now=now or timezone.now())
    if card.skill in MILESTONES:
        card.state = ReviewCardState.SUSPENDED
        card.suspended_reason = "delayed_check_complete"
        card.save(update_fields=["state", "suspended_reason", "updated_at"])
