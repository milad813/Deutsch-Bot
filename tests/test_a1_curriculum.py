"""A1 curriculum integration tests: 12 lessons, prerequisite chain, idempotent
seed, and end-to-end drive through every lesson (spec 7.2)."""
import uuid

import pytest
from django.core.management import call_command

from apps.curriculum.models import ContentStatus, Lesson, Prerequisite
from apps.exercises.models import RevisionOption
from apps.learning import services
from apps.learning.models import LearningSession, SessionMode, SessionState
from tests.test_learning_flow import _correct_option_answer, _token_answer


@pytest.fixture
def a1_db(db):
    """Seed the whole A1 map — the builder is idempotent, so re-running it
    per test costs only get_or_create checks and keeps tests independent."""
    call_command("seed_a1_curriculum", verbosity=0)


@pytest.fixture
def any_user(a1_db):
    from apps.accounts.models import User

    return User.objects.create_user(username="a1-learner", password="test-pass-123", display_name="A1")


def _lesson_slugs():
    return list(Lesson.objects.filter(unit__course__slug="a1-foundation").order_by("unit__order", "id").values_list("slug", flat=True))


def _drive_best_effort(user, session):
    """Answer every item with a valid shape, correct where derivable from
    authored data (options/tokens/accepted). Production answers may be wrong —
    the goal is flow integrity, not correctness."""
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.kind == "summary":
            return session
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            if current.state == "unavailable":
                services.advance(user=user, session_id=session.id)
                continue
            pres = services.present_activity(user=user, session_id=session.id, order=current.order)
            rendered = pres.rendered
            if rendered["type"] == "options":
                answer = _correct_option_answer(current, pres)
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


pytestmark = pytest.mark.django_db


class TestA1Curriculum:
    def test_twelve_published_lessons(self, any_user):
        lessons = Lesson.objects.filter(unit__course__slug="a1-foundation", status=ContentStatus.PUBLISHED)
        assert lessons.count() == 12

    def test_each_lesson_has_full_anatomy(self, any_user):
        for lesson in Lesson.objects.filter(unit__course__slug="a1-foundation"):
            assert lesson.vocabulary.filter(role="target").count() >= 5, lesson.slug
            assert lesson.passages.filter(status="published").exists(), lesson.slug
            learn = lesson.exercises.filter(stage="learn")
            assessment = lesson.exercises.filter(stage="assessment")
            assert learn.count() >= 8, lesson.slug
            assert assessment.count() == 4, lesson.slug
            assert lesson.lesson_objectives.count() >= 3, lesson.slug
            # every learn exercise has at least one authored hint (assessment: none)
            for link in learn.select_related("exercise"):
                revision = link.exercise.published_revision
                assert revision is not None and not revision.is_suspended, lesson.slug
                assert revision.hints.count() >= 1, (lesson.slug, link.exercise.source)
            for link in assessment.select_related("exercise"):
                revision = link.exercise.published_revision
                assert revision.hints.count() == 0, lesson.slug
            # reorder variants must keep their token count consistent with
            # the effective correct_order (regression: l05/l08 variants crashed grading)
            for link in lesson.exercises.select_related("exercise"):
                revision = link.exercise.published_revision
                policy = revision.answer_policy.payload
                if policy.get("answer_kind") != "token_order":
                    continue
                for variant in policy.get("variants") or []:
                    tokens = (variant.get("prompt") or {}).get("tokens") or (revision.prompt or {}).get("tokens", [])
                    order = (variant.get("policy") or {}).get("correct_order") or policy.get("correct_order", [])
                    assert sorted(order) == list(range(len(tokens))), (lesson.slug, link.exercise.source)

    def test_prerequisite_chain(self, any_user):
        """Each lesson softly requires the previous one, in the authored
        spec order (which is also the unit/topic order)."""
        from apps.curriculum.content import a1 as a1_modules

        slugs = [spec["slug"] for spec in a1_modules.LESSONS]
        for prev_slug, nxt_slug in zip(slugs, slugs[1:]):
            prev = Lesson.objects.get(slug=prev_slug)
            nxt = Lesson.objects.get(slug=nxt_slug)
            assert Prerequisite.objects.filter(lesson=nxt, required=prev).exists(), (prev_slug, nxt_slug)

    def test_seed_is_idempotent(self, any_user):
        before_exercises = Lesson.objects.filter(unit__course__slug="a1-foundation").count()
        call_command("seed_a1_curriculum", verbosity=0)
        after_exercises = Lesson.objects.filter(unit__course__slug="a1-foundation").count()
        assert before_exercises == after_exercises == 12

    def test_every_lesson_completes_end_to_end(self, any_user):
        """All 12 lessons: start → answer (best effort) → finish → summary."""
        from apps.curriculum.content import a1 as a1_modules

        for slug in [spec["slug"] for spec in a1_modules.LESSONS]:
            lesson = Lesson.objects.get(slug=slug)
            session, created = services.start_lesson_session(user=any_user, lesson=lesson)
            assert created is True, lesson.slug
            _drive_best_effort(any_user, session)
            session.refresh_from_db()
            assert session.current_activity.kind == "summary", lesson.slug
            summary = services.finish(user=any_user, session_id=session.id)
            assert summary["counts"]["skipped"] == 0, lesson.slug
            assert summary["assessment"], lesson.slug
            session.refresh_from_db()
            assert session.state == SessionState.COMPLETED

    def test_only_one_open_session_per_user(self, any_user):
        """The partial unique constraint keeps one open lesson per user."""
        lesson_a = Lesson.objects.get(slug="stell-dich-vor")
        lesson_b = Lesson.objects.get(slug="meine-familie")
        services.start_lesson_session(user=any_user, lesson=lesson_a)
        # a different lesson starts its own session — but resuming the same lesson is idempotent
        session2, created = services.start_lesson_session(user=any_user, lesson=lesson_b)
        assert created is True
        session3, created = services.start_lesson_session(user=any_user, lesson=lesson_b)
        assert created is False and session3.id == session2.id

    def test_assessment_items_reject_help(self, any_user):
        from apps.exercises.models import RevisionOption

        lesson = Lesson.objects.get(slug="meine-familie")
        session, _ = services.start_lesson_session(user=any_user, lesson=lesson)
        services.observe_activity(user=any_user, session_id=session.id, order=0, payload={})
        services.observe_activity(user=any_user, session_id=session.id, order=1, payload={})
        # drive everything with correct-ish answers until the first assessment item
        while True:
            session.refresh_from_db()
            current = session.current_activity
            if current is None or current.kind == "summary":
                return
            if current.kind == "assessment_item":
                with pytest.raises(services.InvalidError):
                    services.request_hint(user=any_user, session_id=session.id, order=current.order)
                return
            if current.kind in {"exercise", "review_warmup_item"}:
                pres = services.present_activity(user=any_user, session_id=session.id, order=current.order)
                rendered = pres.rendered
                if rendered["type"] == "options":
                    answer = _correct_option_answer(current, pres)
                elif rendered["type"] == "tokens":
                    answer = _token_answer(current)
                else:
                    policy = current.revision.answer_policy.payload
                    answer = {"type": "text", "value": policy.get("accepted", ["gut"])[0]}
                services.submit_attempt(
                    user=any_user, session_id=session.id, order=current.order,
                    presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
                    answer=answer,
                )
                services.advance(user=any_user, session_id=session.id)
            else:
                services.observe_activity(user=any_user, session_id=session.id, order=current.order, payload={})


def test_lesson2_fully_correct_answers(any_user, a1_db):
    """Lesson 2 (Zahlen) answered fully correctly — assessment included."""
    lesson = Lesson.objects.get(slug="zahlen-und-buchstabieren")
    session, _ = services.start_lesson_session(user=any_user, lesson=lesson)
    answers_by_key = {
        "e3": "die Nummer",
        "e5": "buchstabiere",
        "e6": "Ist das deine Adresse",
        "e7": "Meine Telefonnummer ist 123.",
        "e8": "Ich heiße Reza und meine Nummer ist 123.",
        "e8:v": "Meine Nummer ist 123 und ich heiße Reza.",
        "a2": "zählt",
        "a4": "Ich buchstabiere meinen Namen.",
    }
    while True:
        session.refresh_from_db()
        current = session.current_activity
        if current is None or current.kind == "summary":
            break
        if current.kind in {"exercise", "assessment_item", "review_warmup_item"}:
            pres = services.present_activity(user=any_user, session_id=session.id, order=current.order)
            rendered = pres.rendered
            source = current.revision.exercise.source.rsplit(":", 1)[-1]
            if rendered["type"] == "options":
                vidx = rendered.get("variant_index") or 0
                key = "e8:v" if vidx and source == "e8" else source
                wanted = answers_by_key.get(key, "").casefold().strip(" .!?")
                match = next(
                    (i for i in rendered["items"]
                     if wanted and str(i.get("de", "")).casefold().strip(" .!?") == wanted),
                    None,
                )
                answer = (
                    {"type": "option", "option_id": str(match["option_id"])}
                    if match else _correct_option_answer(current, pres)
                )
            elif rendered["type"] == "tokens":
                answer = _token_answer(current)
            else:
                key = source
                vidx = rendered.get("variant_index") or 0
                if vidx and source == "e8":
                    key = "e8:v"
                answer = {"type": "text", "value": answers_by_key[key]}
            services.submit_attempt(
                user=any_user, session_id=session.id, order=current.order,
                presentation_id=str(pres.id), idempotency_key=uuid.uuid4().hex,
                answer=answer,
            )
            services.advance(user=any_user, session_id=session.id)
        else:
            services.observe_activity(user=any_user, session_id=session.id, order=current.order, payload={})

    summary = services.finish(user=any_user, session_id=session.id)
    counts = summary["counts"]
    results = [
        (a.order, a.kind, a.result, a.revision.exercise.source if a.revision_id else "")
        for a in session.activities.order_by("order")
        if a.kind in {"exercise", "assessment_item"}
    ]
    # practice counts cover the 8 learning exercises; assessment is separate
    assert counts["correct_independent"] == 8, [r for r in results if r[2] != "correct_independent"]
    assert counts["incorrect"] == 0
    assessment = summary["assessment"]
    assert assessment["grammar"]["correct_independent"] == 2
    assert assessment["vocabulary"]["correct_independent"] == 1
    assert assessment["writing"]["correct_independent"] == 1
