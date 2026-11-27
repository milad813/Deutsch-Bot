import pytest

from apps.learning import services
from apps.learning.models import ActivityKind, LearningSession, SessionActivity


def test_lesson_snapshot_exposes_ordered_stage_metadata(user, lesson):
    session, _ = services.start_lesson_session(user=user, lesson=lesson)

    snapshot = services.get_snapshot(user=user, session_id=session.id)

    assert snapshot["session"]["stage_key"] == "input"
    assert snapshot["session"]["stage_label_fa"] == "ورودی"
    assert snapshot["session"]["stage_position"] == 1
    assert snapshot["session"]["stage_count"] == 5
    assert snapshot["session"]["stages"] == [
        {"key": "input", "label_fa": "ورودی"},
        {"key": "practice", "label_fa": "تمرین"},
        {"key": "production", "label_fa": "تولید"},
        {"key": "assessment", "label_fa": "آزمون"},
        {"key": "summary", "label_fa": "جمع‌بندی"},
    ]


@pytest.mark.parametrize("mode", ["review", "remediation"])
def test_review_flow_snapshot_uses_review_and_summary_stages(user, mode):
    session = LearningSession.objects.create(user=user, mode=mode, state="active")
    SessionActivity.objects.create(
        session=session, order=0, kind=ActivityKind.REVIEW_WARMUP_ITEM, payload={}
    )
    SessionActivity.objects.create(session=session, order=1, kind=ActivityKind.SUMMARY, payload={})
    session.current_activity = session.activities.get(order=0)
    session.save(update_fields=["current_activity"])

    snapshot = services.get_snapshot(user=user, session_id=session.id)

    assert snapshot["session"]["stage_key"] == "review"
    assert snapshot["session"]["stages"] == [
        {"key": "review", "label_fa": "مرور"},
        {"key": "summary", "label_fa": "جمع‌بندی"},
    ]


def test_empty_session_snapshot_has_no_current_stage(user):
    session = LearningSession.objects.create(user=user, mode="review", state="active")

    snapshot = services.get_snapshot(user=user, session_id=session.id)

    assert snapshot["session"]["stage_key"] == "none"
    assert snapshot["session"]["stage_position"] == 0
    assert snapshot["session"]["stage_count"] == 0
    assert snapshot["session"]["stages"] == []
