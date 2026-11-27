"""Grading of review items generated per card (spec 12.3).

Review items are not curated exercise revisions; their versioned policy is
built from the card target at session start. Grading delegates to the shared
pure grader so review evidence and lesson evidence follow the same rules.
"""


def grade_review_item(payload: dict, answer: dict, help_flags: dict | None):
    """Returns (outcome, evaluator, policy_version)."""
    from apps.exercises import grading as exercise_grading

    policy = payload.get("policy") or {}
    outcome = exercise_grading.grade_with_policy(answer, policy, help_flags)
    return outcome, "review_rule_v0", f"{policy.get('answer_kind', '?')}:review-v0"
