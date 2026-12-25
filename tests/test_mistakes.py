"""Mistakes notebook tests (spec 13, AC06–AC08) — through the real services."""
import uuid
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.learning import services
from apps.learning.models import ActivityKind, ResultCategory, SessionMode
from apps.mistakes import services as mistakes_services
from apps.mistakes.models import ErrorInstance, ErrorStatus, ErrorType, HelpType
from tests.test_learning_flow import _token_answer


@pytest.fixture
def session(user, lesson):
    return services.start_lesson_session(user=user, lesson=lesson)[0]


def _wrong_option_answer(session, order):
    from apps.exercises.models import RevisionOption

    activity = session.activities.get(order=order)
    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    return {"type": "option", "option_id": str(wrong.id)}


def _pres_and_submit(user, session, order, answer, help_flags=None):
    session.refresh_from_db()
    current = session.current_activity
    if current is not None and current.order != order:
        order = current.order  # immediate retries may have shifted orders
    pres = services.present_activity(user=user, session_id=session.id, order=order)
    return services.submit_attempt(
        user=user, session_id=session.id, order=order,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer=answer, help_flags=help_flags or {},
    )


def _order_of(session, ex_key):
    # Immediate retries shift orders and duplicate the source; resolve the
    # first still-unanswered occurrence at call time.
    candidates = [
        a for a in session.activities.order_by("order")
        if a.revision_id and a.revision.exercise.source.endswith(f":{ex_key}")
    ]
    for a in candidates:
        if a.state in {"ready", "presented"}:
            return a.order
    if candidates:
        return candidates[0].order
    raise AssertionError(f"exercise {ex_key} not in session")


def _error(user, ex_key):
    return ErrorInstance.objects.get(user=user, source_key=f"exercise:seed:a1:v1:stell-dich-vor:{ex_key}")


def _drive_to(user, session, order):
    target_id = session.activities.get(order=order).id
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.id == target_id:
            return
        if current.kind in {ActivityKind.EXERCISE, ActivityKind.ASSESSMENT_ITEM, ActivityKind.REVIEW_WARMUP_ITEM}:
            pres = services.present_activity(user=user, session_id=session.id, order=current.order)
            rendered = pres.rendered
            if rendered["type"] == "options":
                answer = {"type": "option", "option_id": str(rendered["items"][0]["option_id"])}
            elif rendered["type"] == "tokens":
                answer = _token_answer(current)
            else:
                answer = {"type": "text", "value": "das Buch"}
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})


def test_wrong_answer_opens_error_with_type_and_reference(user, session):
    """AC06: a wrong answer produces a specific, inspectable error instance."""
    order_e1 = _order_of(session, "e1")
    _drive_to(user, session, order_e1)  # e1 reading question
    evaluation, _ = _pres_and_submit(user, session, order_e1, _wrong_option_answer(session, order_e1))
    assert evaluation.result == ResultCategory.INCORRECT

    error = _error(user, "e1")
    assert error.status == ErrorStatus.OPEN
    assert error.error_type == ErrorType.MEANING
    assert error.skill == "reading"
    assert error.times_seen == 1
    assert error.reference_answer  # correction stored for the notebook page
    assert error.attempt_id is not None
    assert error.cluster is not None


def test_missing_article_error_is_typed_separately(user, session):
    """املا/آرتیکل از معنی جدا و فیلترپذیر (spec 13)."""
    order_e3 = _order_of(session, "e3")
    _drive_to(user, session, order_e3)  # e3 typed_recall «der Name»
    _pres_and_submit(user, session, order_e3, {"type": "text", "value": "Name"})  # article missing
    error = _error(user, "e3")
    assert error.error_type == ErrorType.ARTICLE
    assert error.reference_answer == "der Name"


def test_reveal_records_error_without_incorrect_penalty(user, session):
    order_e3 = _order_of(session, "e3")
    _drive_to(user, session, order_e3)
    evaluation, _ = _pres_and_submit(
        user, session, order_e3, {"type": "text", "value": ""}, help_flags={"revealed": True}
    )
    assert evaluation.result == ResultCategory.REVEALED
    error = _error(user, "e3")
    assert error.help_type == HelpType.REVEAL
    assert error.status == ErrorStatus.OPEN


def test_immediate_correct_after_error_only_starts_practicing(user, session):
    """AC07: درست‌زدن فوری بعد از خطا resolved نمی‌شود.

    The success path used here is exactly what a later remediation session's
    submit calls with the same source_key."""
    order_e3 = _order_of(session, "e3")
    _drive_to(user, session, order_e3)
    _pres_and_submit(user, session, order_e3, {"type": "text", "value": "das Name"})  # wrong
    error = _error(user, "e3")
    assert error.status == ErrorStatus.OPEN
    mistakes_services.record_success(user, source_key=error.source_key, now=timezone.now())
    error.refresh_from_db()
    assert error.status == ErrorStatus.PRACTICING  # remediation started…
    assert error.status != ErrorStatus.RESOLVED    # …but nothing resolved


def test_two_delayed_independent_successes_resolve(user, session):
    """AC08: دو موفقیت مستقل در روزهای جدا، یکی ≥24 ساعت پس از شروع ترمیم."""
    order_e3 = _order_of(session, "e3")
    _drive_to(user, session, order_e3)
    _pres_and_submit(user, session, order_e3, {"type": "text", "value": "das Name"})  # wrong → open
    source_key = _error(user, "e3").source_key

    # Anchor in Tehran-morning so +2h/+20h/+30h land on the intended local
    # days regardless of when the suite runs (AC18: local days matter).
    import zoneinfo

    teh = zoneinfo.ZoneInfo("Asia/Tehran")
    now = timezone.now().astimezone(teh).replace(hour=9, minute=0, second=0, microsecond=0)
    # success #1: starts remediation (even seconds after the error)
    assert mistakes_services.record_success(user, source_key=source_key, now=now) is False
    error = _error(user, "e3")
    assert error.status == ErrorStatus.PRACTICING

    # same-day repeat never inflates the ledger
    assert mistakes_services.record_success(user, source_key=source_key, now=now + timedelta(hours=2)) is False
    error.refresh_from_db()
    assert len(error.independent_success_dates) == 1

    # success #2 within 24h of remediation start → waits
    assert mistakes_services.record_success(user, source_key=source_key, now=now + timedelta(hours=20)) is False
    error.refresh_from_db()
    assert error.status == ErrorStatus.AWAITING_DELAYED_CHECK

    # success #3 on a third local day, ≥24h after start → resolved
    assert mistakes_services.record_success(user, source_key=source_key, now=now + timedelta(days=2)) is True
    error.refresh_from_db()
    assert error.status == ErrorStatus.RESOLVED
    assert error.resolved_at is not None


def test_new_error_occurrence_reopens_and_invalidates_old_evidence(user, session):
    order_e3 = _order_of(session, "e3")
    _drive_to(user, session, order_e3)
    _pres_and_submit(user, session, order_e3, {"type": "text", "value": "das Name"})
    source_key = _error(user, "e3").source_key
    now = timezone.now()
    mistakes_services.record_success(user, source_key=source_key, now=now)

    # the same mistake happens again later → reopen, remediation evidence reset
    later = now + timedelta(days=2)
    mistakes_services.record_error(
        user,
        source_key=source_key,
        skill="vocabulary",
        now=later,
        error_type=ErrorType.ARTICLE,
        user_answer={"type": "text", "value": "das Name"},
        reference_answer="der Name",
    )
    error = _error(user, "e3")
    assert error.status == ErrorStatus.OPEN
    assert error.times_seen == 2
    assert error.independent_success_dates == []  # fresh evidence window
    assert ErrorInstance.objects.filter(user=user, source_key=source_key).count() == 1  # not duplicated


def test_correct_answer_without_error_creates_nothing(user, session):
    order_e1 = _order_of(session, "e1")
    _drive_to(user, session, order_e1)
    from apps.exercises.models import RevisionOption

    activity = session.activities.get(order=order_e1)
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)
    pres = services.present_activity(user=user, session_id=session.id, order=order_e1)
    services.submit_attempt(
        user=user, session_id=session.id, order=order_e1,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(correct.id)},
    )
    assert ErrorInstance.objects.filter(user=user).count() == 0


def test_manual_archive_is_not_success(user, session):
    order_e1 = _order_of(session, "e1")
    _drive_to(user, session, order_e1)
    _pres_and_submit(user, session, order_e1, _wrong_option_answer(session, order_e1))  # wrong
    error = _error(user, "e1")
    mistakes_services.archive(user, error.id)
    error.refresh_from_db()
    assert error.status == ErrorStatus.ARCHIVED
    assert error.status != ErrorStatus.RESOLVED

    mistakes_services.report_label(user, error.id, note="برچسب غلط است")
    error.refresh_from_db()
    assert error.label_reported is True
    assert error.label_report_note == "برچسب غلط است"


def test_remediation_start_resumes_open_session_without_due_errors(user, session):
    session.mode = SessionMode.REVIEW
    session.save(update_fields=["mode"])

    resumed, created = mistakes_services.start_remediation_session(user)

    assert resumed is not None
    assert created is False
    assert resumed.id == session.id
    assert resumed.mode == SessionMode.REVIEW


def test_remediation_start_resumes_open_session_with_unpresentable_errors(user, session):
    session.mode = SessionMode.REMEDIATION
    session.save(update_fields=["mode"])
    order_e1 = _order_of(session, "e1")
    _drive_to(user, session, order_e1)
    _pres_and_submit(user, session, order_e1, _wrong_option_answer(session, order_e1))
    error = ErrorInstance.objects.filter(user=user).first()
    assert error is not None
    error.revision.is_published = False
    error.revision.save(update_fields=["is_published"])

    resumed, created = mistakes_services.start_remediation_session(user)

    assert resumed is not None
    assert created is False
    assert resumed.id == session.id
    assert resumed.mode == SessionMode.REMEDIATION


def test_remediation_session_presents_failed_items(user, session):
    order_e1 = _order_of(session, "e1")
    _drive_to(user, session, order_e1)
    _pres_and_submit(user, session, order_e1, _wrong_option_answer(session, order_e1))  # wrong
    remediation, created = mistakes_services.start_remediation_session(user)
    assert remediation is not None
    assert created is True
    assert remediation.mode == SessionMode.REMEDIATION
    activities = list(remediation.activities.order_by("order"))
    assert len(activities) == 1
    assert activities[0].revision.exercise.source.endswith("e1")
    assert remediation.current_activity.order == 0


def test_remediating_the_same_mistake_in_new_session_counts(user, session):
    """Real end-to-end remediation: error → remediation session → independent
    correct answer → practicing (never resolved immediately, AC07)."""
    order_e1 = _order_of(session, "e1")
    _drive_to(user, session, order_e1)
    _pres_and_submit(user, session, order_e1, _wrong_option_answer(session, order_e1))  # wrong
    remediation, created = mistakes_services.start_remediation_session(user)
    assert created is True
    activity = remediation.current_activity
    pres = services.present_activity(user=user, session_id=remediation.id, order=activity.order)
    from apps.exercises.models import RevisionOption
    correct = RevisionOption.objects.get(revision=activity.revision, is_correct=True)
    evaluation, _ = services.submit_attempt(
        user=user, session_id=remediation.id, order=activity.order,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(correct.id)},
    )
    assert evaluation.result == ResultCategory.CORRECT_INDEPENDENT
    error = _error(user, "e1")
    assert error.status == ErrorStatus.PRACTICING
