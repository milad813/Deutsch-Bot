"""AI system prompt follows the lesson level."""
from apps.ai.prompts import _context, _system, explain_messages


def test_system_prompt_switches_level():
    assert "سطح A1" in _system()
    assert "سطح A2" in _system({"level": "A2"})
    assert "سطح A1" in _system({"level": "A1"})
    assert "سطح B1" in _system({"level": "B1"})


def test_explain_messages_use_context_level():
    messages = explain_messages({"level": "A2", "word": "die Wohnung"})
    assert "سطح A2" in messages[0]["content"]
    assert "<<<CONTEXT>>>" in messages[1]["content"]
    assert _context({"level": "A2"}).startswith("<<<CONTEXT>>>")
