"""Static checks for authored lesson specs (spec 9.2).

The validator runs on the in-code specs, before any database write, so an
authoring mistake fails the seed/CI instead of shipping a silently
unmatchable answer pattern.
"""
from apps.exercises.grading import validate_pattern

_TRAINABLE_KINDS = {
    "recognition_meaning",
    "typed_recall",
    "cloze_typed",
    "cloze_choice",
    "reorder",
    "transform",
    "guided_production",
    "reading_question",
    "listening_choice",
    "error_correction",
}


def _validate_policies(label: str, policy: dict | None, errors: list[str]) -> None:
    if not isinstance(policy, dict):
        errors.append(f"{label}: policy is missing")
        return
    for pattern in policy.get("patterns") or []:
        try:
            validate_pattern(pattern)
        except ValueError as exc:
            errors.append(f"{label}: {exc}")
    if policy.get("answer_kind") == "text" and not (
        policy.get("patterns") or policy.get("accepted")
    ):
        errors.append(f"{label}: text answer has neither pattern nor accepted list")


def _validate_exercise(slug: str, ex: dict, errors: list[str]) -> None:
    key = ex.get("key", "?")
    label = f"{slug}/{key}"
    kind = ex.get("kind")
    if kind not in _TRAINABLE_KINDS:
        errors.append(f"{label}: unknown exercise kind {kind!r}")
        return
    if kind == "guided_production" and not ex.get("policy", {}).get("patterns"):
        errors.append(f"{label}: guided production needs at least one pattern")
    _validate_policies(label, ex.get("policy"), errors)
    for idx, variant in enumerate(ex.get("policy", {}).get("variants") or [], start=1):
        _validate_policies(f"{label}/variant{idx}", variant.get("policy"), errors)
    if ex.get("stage") == "assessment" and ex.get("hints"):
        errors.append(f"{label}: assessment items must not carry hints")


def validate_specs(specs: list[dict]) -> list[str]:
    errors: list[str] = []
    for spec in specs:
        slug = spec.get("slug", "?")
        if not spec.get("objectives"):
            errors.append(f"{slug}: no learning objectives")
        if not spec.get("exercises"):
            errors.append(f"{slug}: no exercises")
        for ex in spec.get("exercises", []):
            _validate_exercise(slug, ex, errors)
    return errors
