"""Four-option conversion for the mobile, tap-only learner loop.

The learner studies on a phone and does not type or record voice, so every
graded activity is presented as exactly four tappable options. Authored
option exercises already satisfy this; typed recall, cloze, transform,
guided production, free writing and sentence reordering are converted here
at presentation time. The correct surface comes from the authored answer
policy; distractors are deterministic near-miss mutations (wrong article,
verb-second errors, register swaps, umlaut/spelling slips) so the choice
still tests the targeted form instead of random unrelated text.

Nothing in this module decides correctness for grading: callers map the
chosen option back to the original answer shape (text/tokens) and let the
existing policy grader judge it, except free writing, whose model answer
is graded as a plain correct/incorrect choice.
"""
import random
import re
import uuid

ARTICLES = ("der", "die", "das")
_PRONOUN_SWAPS = {
    "ich": "er", "er": "ich", "sie": "er", "du": "Sie", "Sie": "du",
    "wir": "ihr", "ihr": "wir", "mein": "dein", "dein": "mein",
    "meine": "deine", "deine": "meine",
}
_UMLAUT_STRIP = str.maketrans({"ä": "a", "ö": "o", "ü": "u", "Ä": "A", "Ö": "O", "Ü": "U", "ß": "ss"})


def _norm(text: str) -> str:
    return " ".join(str(text).split()).casefold().strip(" .!?")


def _mutations(correct: str) -> list[str]:
    """Plausible wrong surfaces for one correct German surface."""
    text = " ".join(str(correct).split())
    words = text.split(" ")
    out: list[str] = []

    def add(candidate: str) -> None:
        candidate = " ".join(str(candidate).split())
        if candidate and _norm(candidate) != _norm(text) and candidate not in out:
            out.append(candidate)

    lowered = [w.casefold().strip(".,!?") for w in words]
    # Wrong article / missing article (the classic Persian-speaker trap).
    if lowered and lowered[0] in ARTICLES:
        rest = " ".join(words[1:])
        for article in ARTICLES:
            if article != lowered[0]:
                add(f"{article} {rest}")
        add(rest)
    # Register / pronoun swaps (du vs Sie, ich vs er, mein vs dein).
    for index, word in enumerate(words):
        bare = word.strip(".,!?")
        if bare in _PRONOUN_SWAPS:
            swapped = list(words)
            swapped[index] = word.replace(bare, _PRONOUN_SWAPS[bare])
            add(" ".join(swapped))
    # Verb-second errors: verb to the end, subject/verb swap, tail swap.
    if len(words) >= 3:
        add(" ".join([words[0], *words[2:], words[1]]))
        add(" ".join([words[1], words[0], *words[2:]]))
        add(" ".join([*words[:-2], words[-1], words[-2]]))
    elif len(words) == 2:
        add(" ".join([words[1], words[0]]))
    # nicht in the wrong slot.
    if "nicht" in lowered:
        index = lowered.index("nicht")
        moved = [w for i, w in enumerate(words) if i != index]
        moved.insert(1 if index != 1 else len(moved), words[index])
        add(" ".join(moved))
    # Umlaut / ß spelling slips.
    stripped = text.translate(_UMLAUT_STRIP)
    if stripped != text:
        add(stripped)
    # Noun capitalization slip.
    for index, word in enumerate(words):
        if len(word) > 1 and word[0].isupper() and index > 0:
            lowered_words = list(words)
            lowered_words[index] = word[0].lower() + word[1:]
            add(" ".join(lowered_words))
            break
    # Verb-ending slips on the likely finite verb (second position / last).
    for index in (1, len(words) - 1, 0):
        if 0 <= index < len(words):
            word = words[index].strip(".,!?")
            for suffix, replacement in (("st", "t"), ("en", "e"), ("t", "st"), ("e", "en")):
                if word.casefold().endswith(suffix) and len(word) > len(suffix) + 1:
                    changed = list(words)
                    changed[index] = words[index].replace(word, word[: -len(suffix)] + replacement)
                    add(" ".join(changed))
    # Last-resort distinct surfaces so we always reach four options.
    if len(words) >= 2:
        add(" ".join(words[:-1]))
        add(f"{text} nicht")
    add(f"nicht {text}")
    add(f"{text} nicht")
    if len(words) == 1:
        add(f"zu {text}")
        add(text.capitalize())
    return out


def four_options(correct: str, extra_distractors=()) -> list[str]:
    """Exactly four distinct surfaces: the correct one plus three near
    misses, shuffled. Authored distractors (wrong-register variants etc.)
    are preferred over generated mutations."""
    correct = " ".join(str(correct).split())
    seen = {_norm(correct)}
    distractors: list[str] = []
    for candidate in [*extra_distractors, *_mutations(correct)]:
        candidate = " ".join(str(candidate).split())
        if candidate and _norm(candidate) not in seen:
            seen.add(_norm(candidate))
            distractors.append(candidate)
        if len(distractors) == 3:
            break
    options = [correct, *distractors]
    random.SystemRandom().shuffle(options)
    return options


def option_rows(surfaces) -> list[dict]:
    """Rendered option rows with opaque ids (no correctness leak)."""
    return [
        {"option_id": uuid.uuid4().hex, "de": surface, "fa": ""}
        for surface in surfaces
    ]


def reorder_surfaces(tokens, correct_order) -> list[tuple[str, list[int]]]:
    """Four sentence surfaces for a reorder item: (surface, order) pairs."""
    tokens = [str(token) for token in tokens]
    correct_order = list(correct_order) if correct_order else list(range(len(tokens)))

    def surface(order):
        return " ".join(tokens[index] for index in order)

    variants: list[list[int]] = [correct_order]
    seen = {_norm(surface(correct_order))}

    def add(order):
        if sorted(order) != list(range(len(tokens))):
            return
        key = _norm(surface(order))
        if key not in seen:
            seen.add(key)
            variants.append(list(order))

    if len(correct_order) >= 3:
        add([correct_order[0], *correct_order[2:], correct_order[1]])
        add([correct_order[1], correct_order[0], *correct_order[2:]])
        add([*correct_order[:-2], correct_order[-1], correct_order[-2]])
        add(list(reversed(correct_order)))
    elif len(correct_order) == 2:
        add([correct_order[1], correct_order[0]])
    # Deterministic rotations until we have four (or run out).
    for shift in range(1, len(correct_order)):
        if len(variants) >= 4:
            break
        add(correct_order[shift:] + correct_order[:shift])
    pairs = [(surface(order), order) for order in variants[:4]]
    random.SystemRandom().shuffle(pairs)
    return pairs


def correct_surface_from_policy(policy: dict, prompt: dict | None = None) -> str:
    """Best authored correct surface for a text policy.

    Guided-production display answers contain slot ellipses
    ("Meine Telefonnummer ist …"); those are templates, not answers, so
    synthesize a concrete correct sentence from the template/pattern.
    """
    accepted = policy.get("accepted") or []
    if accepted:
        return str(accepted[0])
    display = str(policy.get("display_answer") or "")
    if display and "…" not in display and "..." not in display:
        return display
    if policy.get("require_article"):
        req = policy["require_article"]
        return f"{req.get('article', '')} {req.get('lemma', '')}".strip()
    if policy.get("model_de"):
        return str(policy["model_de"])
    template = str((prompt or {}).get("template_de") or "")
    if "___" in template:
        surface = template
        while "___" in surface:
            prefix = surface[: surface.index("___")].casefold()
            filler = "123" if ("nummer ist" in prefix or "telefonnummer ist" in prefix) else "Reza"
            surface = surface.replace("___", filler, 1)
        return surface
    patterns = policy.get("patterns") or []
    if patterns:
        segments = patterns[0].get("segments") or []
        fillers = iter(["Reza", "123", "Tehran", "25"])
        parts = []
        for segment in segments:
            parts.append(" ".join(segment))
            parts.append(next(fillers, "Reza"))
        surface = " ".join(parts).strip()
        return surface[:1].upper() + surface[1:] + "."
    return display


def authored_distractors(policy: dict) -> list[str]:
    register = policy.get("register") or {}
    return [str(item) for item in (register.get("wrong_register_variants") or [])]


_SENTENCE_END = re.compile(r"[.!?]+$")


def strip_terminal(text: str) -> str:
    return _SENTENCE_END.sub("", str(text).strip())
