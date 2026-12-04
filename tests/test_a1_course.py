import json
import uuid
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

import pytest
from django.core.management import call_command
from django.db import connections, transaction
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.content.models import VocabularyEntry
from apps.curriculum.content.a1_topics import TOPICS
from apps.curriculum.models import Course, Lesson, Unit
from apps.exercises.models import ExerciseRevision
from apps.learning import a1_course, services
from apps.learning.a1_questions import (
    grammar_question_counts, grammar_questions, normalize, vocabulary_question, vocabulary_recap_questions,
)
from apps.learning.models import Attempt, LearningSession, ResultCategory, SessionState
from apps.reviews.models import ReviewCard, ReviewEvent


@pytest.fixture
def a1_lessons(db):
    course = Course.objects.create(slug="starten-wir-a1", title_fa="Starten wir", level="A1")
    lessons = {}
    for number in range(1, 13):
        unit = Unit.objects.create(course=course, order=number, title_fa=f"درس {number}")
        lessons[number] = Lesson.objects.create(
            unit=unit, slug=f"starten-a1-{number}", title_fa=f"درس {number}",
            title_de=f"Lektion {number}", status="published",
        )
    call_command("import_vocabulary_csv", verbosity=0)
    return lessons


def choose(activity, *, correct):
    option = activity.revision.options.filter(is_correct=correct).first()
    return {"type": "option", "option_id": str(option.pk)}


def set_due(user):
    ReviewCard.objects.filter(user=user).update(due_at=timezone.now() - timedelta(hours=1))


@pytest.mark.django_db
@pytest.mark.parametrize(("action", "part", "section"), [
    ("vocab-path", "continue", "vocabulary"),
    ("vocab-quiz", "", "vocabulary"),
    ("grammar", "indefinite-dative", "grammar"),
    ("grammar-extra", "indefinite-dative", "grammar"),
])
def test_a1_start_returns_the_owned_runner_in_one_response(client, user, second_user, a1_lessons, action, part, section):
    client.force_login(user)
    slug = a1_lessons[7].slug
    url_name = "a1_study_start" if part else "a1_quiz_start"
    args = [slug, action, part] if part else [slug]
    url = reverse(f"api:{url_name}", args=args)
    page = client.get(reverse("curriculum:a1_section", args=[slug, section]), {"partial": 1})
    assert f'data-api="{url}"' in page.json()["data"]["html"]
    assert client.get(url).status_code == 405
    body = client.post(url, {}, content_type="application/json").json()
    assert body["ok"]
    session_id = body["data"]["session_id"]
    assert body["redirect"] == reverse("learning:runner", args=[session_id])
    assert body["ui"]["nav_key"] == "runner"
    assert 'id="runner-root"' in body["ui"]["html"]
    assert not {"correct_option", "is_correct", "accepted"}.intersection(json.dumps(body).split('"'))
    assert client.post(reverse(f"curriculum:{url_name}", args=args)).url == body["redirect"]
    client.force_login(second_user)
    assert client.get(body["redirect"], {"partial": 1}).status_code == 404


@pytest.mark.django_db
def test_a1_start_api_requires_auth_and_csrf_and_handles_empty_review(client, user):
    url = reverse("api:a1_review_start")
    assert client.post(url).status_code == 401
    client = Client(enforce_csrf_checks=True)
    client.force_login(user)
    assert client.post(url).status_code == 403
    client.get(reverse("settings"))
    response = client.post(url, headers={"X-CSRFToken": client.cookies["csrftoken"].value})
    assert response.status_code == 200
    assert response.json()["redirect"] is None
    assert "مروری موعددار نیست" in response.json()["message_fa"]
    assert not LearningSession.objects.filter(user=user).exists()


def test_all_grammar_topics_have_teaching_and_expanded_choice_banks():
    assert set(TOPICS) == set(range(1, 13))
    assert [topic.key for topic in TOPICS[7]] == [
        "calendar-date", "indefinite-dative", "past-sein", "regular-perfect",
    ]
    for topics in TOPICS.values():
        assert len({topic.key for topic in topics}) == len(topics)
        for topic in topics:
            assert len(topic.examples) >= 11
            assert all(card["table"]["rows"] for card in topic.cards())
            main, extra = grammar_questions(topic), grammar_questions(topic, extra=True)
            assert (len(main), len(extra)) == grammar_question_counts(topic)
            assert len(main) >= 24 and len(extra) >= 19
            bank = main + extra
            assert len({(item.title, item.source, item.options) for item in bank}) == len(bank)
            assert all(len({normalize(option) for option in item.options}) == 4 and item.explanation for item in bank)
    for number in TOPICS:
        assert len(list(vocabulary_recap_questions(number))) == 2
        assert all(len(set(item.options)) == 4 and item.explanation for item in vocabulary_recap_questions(number))


@pytest.mark.django_db(transaction=True)
def test_overlapping_question_batches_reuse_published_revisions(django_assert_num_queries):
    questions = grammar_questions(TOPICS[1][0])[:3]
    batch = {("1", question.key): question for question in questions}
    gate = Barrier(2, timeout=10)

    def publish(questions):
        try:
            with transaction.atomic():
                gate.wait()
                return {key: revision.pk for key, revision in a1_course._revisions(questions).items()}
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as executor:
        first = executor.submit(publish, batch)
        second = executor.submit(publish, dict(reversed(list(batch.items())[1:])))
        first_ids, second_ids = first.result(timeout=15), second.result(timeout=15)

    assert second_ids == {key: first_ids[key] for key in second_ids}
    with django_assert_num_queries(1):
        assert {key: revision.pk for key, revision in a1_course._revisions(batch).items()} == first_ids
    revisions = ExerciseRevision.objects.filter(pk__in=first_ids.values()).prefetch_related("options")
    for revision in revisions:
        assert len(revision.options.all()) == 4
        assert sum(option.is_correct for option in revision.options.all()) == 1


@pytest.mark.django_db
def test_all_831_vocabulary_entries_support_every_question_variant(a1_lessons):
    counts = Counter()
    for number, lesson in a1_lessons.items():
        entries = a1_course.entries_for(lesson)
        assert entries == [entry for pack in a1_course.entry_packs(entries) for entry in pack]
        for entry in entries:
            counts[number] += 1
            card = a1_course._word_card(entry, entries)
            assert card["example_de"] and card["example_fa"]
            assert card["more_examples"] or (card["collocation_de"] and card["collocation_fa"])
            bank = [vocabulary_question(entry, entries, variant) for variant in range(6)]
            assert len({(item.title, item.source, item.audio, item.options) for item in bank}) == 6
            assert bank[3].audio
            for question in bank:
                assert len({normalize(option) for option in question.options}) == 4
                assert question.explanation
    assert counts == dict(enumerate([64, 50, 121, 50, 105, 63, 59, 50, 63, 45, 93, 68], 1))


@pytest.mark.django_db
def test_vocabulary_route_resumes_gives_each_word_six_encounters_and_advances(client, user, a1_lessons):
    client.force_login(user)
    lesson = a1_lessons[1]
    path = reverse("curriculum:a1_section", args=[lesson.slug, "vocabulary"])
    start = reverse("curriculum:a1_study_start", args=[lesson.slug, "vocab-path", "continue"])
    assert client.get(path).context["path"]["covered"] == 0
    assert "بستهٔ" not in client.get(path).content.decode()
    response = client.post(start)
    assert client.post(start).url == response.url
    session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:vocab-path:1")
    activities = list(session.activities.select_related("revision").order_by("order"))
    assert activities[0].payload["title_fa"] == "روز اول کلاس"
    assert len(activities[1].payload["more_examples"]) >= 1
    questions = [item for item in activities if item.kind == "exercise"]
    expected = [str(entry.pk) for entry in a1_course.entries_for(lesson)[:8]]
    assert Counter(item.payload["a1_word"] for item in questions) == dict.fromkeys(expected, 6)
    assert sum(bool(item.revision.prompt.get("a1_audio")) for item in questions) >= 8
    assert all(a.payload["a1_word"] != b.payload["a1_word"] for a, b in zip(questions, questions[1:]))

    while session.current_activity.kind != "exercise":
        services.observe_activity(user=user, session_id=session.pk, order=session.current_activity.order, payload={})
        session.refresh_from_db()
    first = session.current_activity
    services.prepare_activity(user=user, session_id=session.pk, activity=first)
    services.submit_attempt(
        user=user, session_id=session.pk, order=first.order,
        presentation_id=str(first.presentations.get(is_open=True).pk),
        idempotency_key="first-word", answer=choose(first, correct=False),
    )
    repair = session.activities.get(payload__a1_retry=True)
    assert repair.order > questions[-1].order
    assert repair.revision_id != first.revision_id

    # Complete the remaining activities so this test also exercises the saved
    # route cursor without replaying questions unrelated to the regression.
    session.activities.filter(kind="exercise", result="").update(
        state="completed", result=ResultCategory.CORRECT_INDEPENDENT,
    )
    session.activities.filter(kind__in=["teach_card", "vocab_intro"]).update(state="completed")
    services.finish(user=user, session_id=session.pk)
    assert "ادامهٔ مسیر واژگان" in client.get(response.url).content.decode()
    assert client.get(path).context["path"]["covered"] == 8
    assert client.post(start).url != response.url
    next_session = LearningSession.objects.get(user=user, study_key=f"{lesson.slug}:vocab-path:2")
    assert next_session.activities.filter(payload__a1_origin=1, payload__a1_word=expected[0]).exists()


@pytest.mark.django_db
def test_later_lessons_include_old_vocabulary_and_grammar_with_origin(user, a1_lessons):
    first_quiz = a1_course.start(user, lesson=a1_lessons[1], action="vocab-quiz")
    first_word = first_quiz.current_activity.payload["a1_word"]
    first_quiz.activities.filter(pk=first_quiz.current_activity_id).update(result=ResultCategory.INCORRECT)

    third = a1_lessons[3]
    route = a1_course.start(user, lesson=third, action="vocab-path", part="continue")
    review = route.activities.filter(payload__a1_review=True).select_related("exercise").order_by("order")
    assert set(review.values_list("payload__a1_origin", "exercise__skill")) == {
        (1, "vocabulary"), (1, "grammar"), (2, "vocabulary"), (2, "grammar"),
    }
    earlier_words = review.filter(payload__a1_origin=1, exercise__skill="vocabulary")
    assert earlier_words.first().payload["a1_word"] == first_word
    assert route.current_activity.revision.options.count() == 4

    grammar = a1_course.start(user, lesson=third, action="grammar", part=TOPICS[3][0].key)
    assert grammar.current_activity.payload["a1_topic_card"]
    assert set(grammar.activities.filter(payload__a1_review=True).values_list("payload__a1_origin", flat=True)) == {1, 2}


@pytest.mark.django_db
def test_course_flow_resumes_and_correct_answer_advances_once(client, user, a1_lessons):
    client.force_login(user)
    lesson = a1_lessons[7]
    path = client.get(reverse("curriculum:starten_path"))
    assert len(path.context["lessons"]) == 12
    assert "مرور امروز" in client.get(reverse("curriculum:today")).content.decode()
    assert "آرشیو مسیر شب‌ها" in path.content.decode()
    grammar = client.get(reverse("curriculum:a1_section", args=[lesson.slug, "grammar"]))
    assert len(grammar.context["topics"]) == 4

    search = client.get(reverse("curriculum:a1_word_list", args=[lesson.slug]), {"q": "Geburtstag"})
    assert search.context["entries"]
    assert len(search.context["entries"]) < 59

    pack = a1_course.start(user, lesson=lesson, action="vocab", part="1")
    activities = list(pack.activities.values_list("kind", flat=True))
    assert activities.count("vocab_intro") == activities.count("exercise") == 8
    assert activities[:4] == ["vocab_intro", "vocab_intro", "vocab_intro", "exercise"]
    assert pack.current_activity.lexeme_id or pack.current_activity.phrase_id

    start = reverse("curriculum:a1_quiz_start", args=[lesson.slug])
    response = client.post(start)
    assert client.post(start).url == response.url
    runner = client.get(response.url)
    assert runner.content.count(b'name="option_id"') == 4
    assert "ارسال پاسخ" not in runner.content.decode()
    session = LearningSession.objects.get(user=user, mode="a1_course", study_key__contains=":vocab-quiz:")
    first = session.current_activity

    def submit(activity, *, correct, key):
        return client.post(
            reverse("api:session_attempt", args=[session.pk, activity.order]),
            json.dumps({
                "presentation_id": str(activity.presentations.get(is_open=True).pk),
                "idempotency_key": key, "answer": choose(activity, correct=correct),
            }),
            content_type="application/json",
        )

    wrong = submit(first, correct=False, key="first")
    assert wrong.status_code == 200, wrong.content
    session.refresh_from_db()
    assert session.current_activity_id == first.pk
    assert "سؤال بعد" in client.get(response.url).content.decode()
    assert client.post(reverse("learning:advance", args=[session.pk]), {"expected_order": first.order}).status_code == 302
    session.refresh_from_db()
    second = session.current_activity
    submission = {
        "presentation_id": str(second.presentations.get(is_open=True).pk),
        "idempotency_key": "second",
        "answer": choose(second, correct=True),
    }
    api = reverse("api:session_attempt", args=[session.pk, second.order])
    for _ in range(2):
        result = client.post(api, json.dumps(submission), content_type="application/json")
        assert result.status_code == 200, result.content
    session.refresh_from_db()
    assert session.current_activity.order == second.order + 1
    assert Attempt.objects.filter(session=session).count() == 2
    assert a1_course.progress(user, [lesson])[0].study["tested"] == 2
    assert a1_course.progress(user, [lesson])[0].study["wrong"] == 1


@pytest.mark.django_db
def test_daily_review_mixes_skills_and_schedules_first_attempt_only(client, user, a1_lessons):
    lesson = a1_lessons[7]
    quiz = a1_course.start(user, lesson=lesson, action="vocab-quiz")
    grammar = a1_course.start(user, lesson=a1_lessons[6], action="grammar", part="definite-dative")
    assert quiz.pk != grammar.pk
    services.observe_activity(user=user, session_id=grammar.pk, order=grammar.current_activity.order, payload={})
    grammar.refresh_from_db()
    services.prepare_activity(user=user, session_id=grammar.pk, activity=grammar.current_activity)

    def submit(session, *, correct, key=None):
        session.refresh_from_db()
        activity = session.current_activity
        services.submit_attempt(
            user=user, session_id=session.pk, order=activity.order,
            presentation_id=str(activity.presentations.get(is_open=True).pk),
            idempotency_key=key or uuid.uuid4().hex, answer=choose(activity, correct=correct),
        )
        return activity

    submit(quiz, correct=False)
    submit(grammar, correct=True)
    set_due(user)
    client.force_login(user)
    body = client.post(reverse("api:a1_review_start")).json()
    review = LearningSession.objects.get(pk=body["data"]["session_id"], user=user)
    assert body["redirect"] == reverse("learning:runner", args=[review.pk])
    assert 'id="runner-root"' in body["ui"]["html"]
    assert [row.exercise.skill for row in review.activities.filter(card__isnull=False)] == ["grammar", "vocabulary"]
    missed = submit(review, correct=False, key="review-first")
    assert ReviewEvent.objects.filter(attempt__session=review, card=missed.card).count() == 1
    next_activity = services.advance(user=user, session_id=review.pk, expected_order=missed.order)
    services.prepare_activity(user=user, session_id=review.pk, activity=next_activity)
    submit(review, correct=True)
    review.refresh_from_db()
    assert review.current_activity.payload["a1_retry"]
    submit(review, correct=True)
    review.refresh_from_db()
    assert review.state == SessionState.COMPLETED
    assert ReviewEvent.objects.filter(attempt__session=review).count() == 2
    assert missed.card.events.filter(result=ResultCategory.INCORRECT).exists()


@pytest.mark.django_db
def test_deferred_repair_never_repeats_the_last_two_exercises(user, a1_lessons):
    session = a1_course.start(user, lesson=a1_lessons[1], action="vocab-path", part="continue")
    exercises = list(
        session.activities.filter(kind="exercise").select_related("revision").order_by("order")
    )
    last = exercises[-1]
    a1_course.append_review_repair(session, last)
    repair = session.activities.get(payload__a1_retry=True)
    recent = {str(exercises[-1].revision_id), str(exercises[-2].revision_id)}
    assert str(repair.revision_id) not in recent
    assert repair.order > last.order


@pytest.mark.django_db
def test_carryover_never_repeats_a_word_back_to_back(user, a1_lessons):
    session = a1_course.start(user, lesson=a1_lessons[7], action="vocab-path", part="continue")
    words = list(
        session.activities.filter(kind="exercise")
        .order_by("order")
        .values_list("payload__a1_word", flat=True)
    )
    assert all(left != right for left, right in zip(words, words[1:]))
