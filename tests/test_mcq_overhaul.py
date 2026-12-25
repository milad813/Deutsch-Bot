"""Mobile MCQ-only overhaul: four options everywhere, no typing/voice."""
from apps.learning import mcq


def test_four_options_distinct_and_contains_correct():
    for correct in ["der Name", "Ich heiße Milad.", "Wie heißt du?", "wohnen"]:
        options = mcq.four_options(correct, [])
        assert len(options) == 4
        assert len({mcq._norm(o) for o in options}) == 4
        assert correct in options


def test_four_options_prefers_authored_distractors():
    options = mcq.four_options("der Name", ["die Name", "das Name", "Name"])
    assert set(options) == {"der Name", "die Name", "das Name", "Name"}


def test_reorder_surfaces_four():
    surfaces = mcq.reorder_surfaces(["Ich", "heiße", "Milad"], [0, 1, 2])
    assert len(surfaces) == 4
    assert ("Ich heiße Milad", [0, 1, 2]) in surfaces


def test_learner_templates_have_no_typing_or_recording():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent / "templates" / "learning"
    for path in root.rglob("*.html"):
        text = path.read_text()
        assert "<textarea" not in text, path
        assert "speaking:task" not in text, path
