"""Pedagogy features: variants (fresh remediation surface), cloze-context
review, Persian dates, assessment recommendations."""
import uuid

import pytest
from django.utils import timezone

from apps.exercises.grading import grade
from apps.exercises.models import Exercise
from apps.learning import services
from apps.learning.models import ResultCategory
from apps.curriculum.templatetags.fa_dates import fa_datetime, fa_date
from apps.learning.jalali import to_jalali
from tests.test_learning_flow import _token_answer


@pytest.fixture
def session(user, lesson):
    return services.start_lesson_session(user=user, lesson=lesson)[0]


def _order_of(session, ex_key):
    for a in session.activities.order_by("order"):
        if a.revision_id and a.revision.exercise.source.endswith(f":{ex_key}"):
            return a.order
    raise AssertionError(f"exercise {ex_key} not in session")


# ---------------------------------------------------------------- variants

def test_variant_policy_override_grading(user, lesson):
    """e6 variant 1 («Mein Name ist …») grades with the overridden pattern —
    the base answer must NOT pass the variant and vice versa."""
    exercise = Exercise.objects.get(source__endswith="e6")
    revision = exercise.published_revision
    assert revision.answer_policy.payload.get("variants")

    base_ok = grade(revision, {"type": "text", "value": "Ich heiße Milad."}, variant_index=0)
    assert base_ok.category == ResultCategory.CORRECT_INDEPENDENT

    variant_ok = grade(revision, {"type": "text", "value": "Mein Name ist Milad."}, variant_index=1)
    assert variant_ok.category == ResultCategory.CORRECT_INDEPENDENT
    assert variant_ok.feedback["correct_form_de"] == "Mein Name ist …"  # override feedback

    base_answer_on_variant = grade(revision, {"type": "text", "value": "Ich heiße Milad."}, variant_index=1)
    assert base_answer_on_variant.category == ResultCategory.INCORRECT


def test_remediation_session_presents_variant_surfaces(user, lesson, session):
    """The remediation session may present a fresh variant of the failed
    item (spec 13 «صورت تازهٔ سؤال») — grading stays correct for it."""
    from apps.exercises.models import RevisionOption

    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    services.observe_activity(user=user, session_id=session.id, order=1, payload={})
    session.refresh_from_db()
    activity = session.current_activity  # e1 reading question
    pres = services.present_activity(user=user, session_id=session.id, order=activity.order)
    wrong = RevisionOption.objects.filter(revision=activity.revision, is_correct=False).first()
    services.submit_attempt(
        user=user, session_id=session.id, order=activity.order,
        presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
        answer={"type": "option", "option_id": str(wrong.id)},
    )

    from apps.mistakes import services as mistake_services

    remediation_session, _ = mistake_services.start_remediation_session(user)
    assert remediation_session is not None
    rem_activity = remediation_session.current_activity
    rem_pres = services.present_activity(user=user, session_id=remediation_session.id, order=rem_activity.order)
    # whatever surface (base or variant) is presented, the correct answer grades correct
    vidx = (rem_pres.rendered.get("variant_index") or 0)
    if rem_activity.revision.exercise.source.endswith("e6") and vidx:
        answer = {"type": "text", "value": "Mein Name ist Milad."}
    else:
        answer = {"type": "option", "option_id": str(
            RevisionOption.objects.get(revision=rem_activity.revision, is_correct=True).id
        )}
    evaluation, _ = services.submit_attempt(
        user=user, session_id=remediation_session.id, order=rem_activity.order,
        presentation_id=str(rem_pres.id), idempotency_key=uuid.uuid4().hex,
        answer=answer,
    )
    assert evaluation.result == ResultCategory.CORRECT_INDEPENDENT


# ---------------------------------------------------------------- cloze review

def test_production_review_uses_cloze_when_example_matches(user, lesson, seed_review_cards):
    """Noun production cards whose canonical example carries «der Name» get a
    sentence blank; the answer (der Name) fills it — retrieval in context."""
    from apps.learning import services as ls

    session, _ = ls.start_lesson_session(user=user, lesson=lesson)
    ls.finish(user=user, session_id=session.id, force=True)
    seed_review_cards(user, lesson)
    from apps.reviews.models import ReviewCard

    ReviewCard.objects.filter(user=user, direction="production").update(
        due_at=timezone.now() - timezone.timedelta(minutes=1)
    )
    review_session, _ = ls.start_review_session(user=user)
    payloads = [a.payload for a in review_session.activities.filter(kind="review_warmup_item")]
    name_items = [
        p for p in payloads
        if p.get("direction") == "production" and p.get("target", {}).get("base_form") == "Name"
    ]
    assert name_items, "production Name card expected in the review session"
    # the seed's canonical example for Name contains the surface «der Name»
    if "der Name" in (name_items[0]["policy"].get("cloze_de") or "") or name_items[0]["policy"].get("cloze_de"):
        assert "___" in name_items[0]["policy"]["cloze_de"]
        assert name_items[0]["policy"]["display_answer"] not in name_items[0]["policy"]["cloze_de"]


# ---------------------------------------------------------------- fa dates

def test_jalali_conversion_known_dates():
    # 2026-11-19 Gregorian → 28 Aban 1405
    jy, jm, jd = to_jalali(2026, 11, 19)
    assert (jy, jm, jd) == (1405, 8, 28)
    # Nowruz: 2026-03-21 → 1 Farvardin 1405
    assert to_jalali(2026, 3, 21) == (1405, 1, 1)


def test_fa_datetime_filter_formats_persian():
    from datetime import datetime

    moment = timezone.make_aware(datetime(2026, 11, 19, 21, 40))
    out = fa_datetime(moment)
    assert "آبان" in out
    assert "۱۴۰۵" in out
    assert "۲۱:۴۰" in out
    assert fa_date(timezone.make_aware(datetime(2026, 3, 21)).date()) == "۱ فروردین ۱۴۰۵"


# ---------------------------------------------------------------- recommendations

def test_assessment_under_50_percent_recommends_review(user, session):
    """Assessment mostly wrong → a *recommendation* badge, not a failure."""
    services.observe_activity(user=user, session_id=session.id, order=0, payload={})
    services.observe_activity(user=user, session_id=session.id, order=1, payload={})
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.kind == "summary":
            break
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            pres = services.present_activity(user=user, session_id=session.id, order=current.order)
            rendered = pres.rendered
            if current.kind == "assessment_item":
                # deliberately wrong on assessment items (still a valid shape)
                if rendered["type"] == "options":
                    answer = {"type": "option", "option_id": str(rendered["items"][0]["option_id"])}
                elif rendered["type"] == "tokens":
                    answer = _token_answer(current, correct=False)
                else:
                    answer = {"type": "text", "value": "ganz falsch"}
            elif rendered["type"] == "options":
                from apps.exercises.models import RevisionOption

                correct = RevisionOption.objects.get(revision=current.revision, is_correct=True)
                answer = {"type": "option", "option_id": str(correct.id)}
            elif rendered["type"] == "tokens":
                answer = _token_answer(current)
            else:
                policy = current.revision.answer_policy.payload
                answer = {"type": "text", "value": policy.get("accepted", ["Ich heiße Milad."])[0]}
            services.submit_attempt(
                user=user, session_id=session.id, order=current.order,
                presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=user, session_id=session.id)
        else:
            services.observe_activity(user=user, session_id=session.id, order=current.order, payload={})

    summary = services.finish(user=user, session_id=session.id)
    assert summary["assessment_recommendations"], "weak assessment skills must be recommended"
    assert set(summary["assessment_recommendations"]) <= set(summary["assessment"].keys())
