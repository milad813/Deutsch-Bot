"""Walk all five nights of a Starten-Wir Lektion through the real services.

Not a pytest suite: a quick end-to-end smoke for the seeded pack. Personal
use only; answer keys are read server-side here (never shipped to clients).

    PYTHONUTF8=1 .venv/Scripts/python.exe scripts/smoke_tutor_week.py [lesson-slug]
"""
import os
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

import django  # noqa: E402

django.setup()

from django.contrib.auth import get_user_model  # noqa: E402

from apps.exercises.models import RevisionOption  # noqa: E402
from apps.learning import services  # noqa: E402
from apps.learning.models import Attempt, LearningSession, SessionActivity  # noqa: E402
from apps.reviews.models import ReviewCard  # noqa: E402
from apps.curriculum.models import Lesson  # noqa: E402
from apps.learning.tutor import start_night_session  # noqa: E402

LESSON_SLUG = sys.argv[1] if len(sys.argv) > 1 else "sw-a1-l01"
OBSERVATIONS = {"objectives_intro", "teach_card", "dialog_reading", "vocab_intro"}


def _answer(activity) -> dict:
    kind = activity.exercise.kind
    if kind in {"recognition_meaning", "cloze_choice", "reading_question", "listening_choice"}:
        option = RevisionOption.objects.filter(revision=activity.revision, is_correct=True).first()
        return {"type": "option", "option_id": str(option.id)}
    if kind == "reorder":
        token_map = activity.payload.get("token_order_map") or {}
        order = sorted(token_map, key=token_map.get)
        return {"type": "tokens", "order": order}
    policy = activity.revision.answer_policy.payload
    accepted = policy.get("accepted") or []
    if accepted:
        return {"type": "text", "value": accepted[0]}
    article = policy.get("require_article") or {}
    if article:
        return {"type": "text", "value": f"{article.get('article', '')} {article.get('lemma', '')}".strip()}
    return {"type": "text", "value": "Ich bin gut."}


def main() -> int:
    user = get_user_model().objects.create_user(username=f"week_{uuid.uuid4().hex[:8]}", password=uuid.uuid4().hex)
    lesson = Lesson.objects.get(slug=LESSON_SLUG)
    try:
        for night_number in range(1, 6):
            session, _ = start_night_session(user=user, lesson=lesson, night_number=night_number)
            for activity in session.activities.order_by("order"):
                if activity.kind in OBSERVATIONS:
                    services.observe_activity(user=user, session_id=session.id, order=activity.order)
                elif activity.kind in {"exercise", "assessment_item"}:
                    print(f"  night {night_number} order {activity.order}: {activity.exercise.kind} {activity.exercise.source}")
                    presentation = services.present_activity(user=user, session_id=session.id, order=activity.order)
                    activity.refresh_from_db()
                    answer = _answer(activity)
                    print(f"    answer: {answer}")
                    services.submit_attempt(
                        user=user,
                        session_id=session.id,
                        order=activity.order,
                        presentation_id=str(presentation.id),
                        idempotency_key=uuid.uuid4().hex,
                        answer=answer,
                    )
                    services.advance(user=user, session_id=session.id)
            summary = services.finish(user=user, session_id=session.id, force=True)
            counts = summary.get("counts", {})
            print(
                f"night {night_number}: completed, "
                f"correct={counts.get('correct_independent', 0)} "
                f"incorrect={counts.get('incorrect', 0)} "
                f"skipped={counts.get('skipped', 0)}"
            )
        cards = ReviewCard.objects.filter(user=user).count()
        print(f"review cards created: {cards}")
        assert cards >= 1
        print("WEEK SMOKE OK")
        return 0
    finally:
        Attempt.objects.filter(user=user).delete()
        SessionActivity.objects.filter(session__user=user).delete()
        LearningSession.objects.filter(user=user).delete()
        ReviewCard.objects.filter(user=user).delete()
        user.delete()


if __name__ == "__main__":
    sys.exit(main())
