"""Deterministic, policy-driven answer grading (spec 11).

The grader is a pure module: no DB access, no request state, fully unit
testable. It maps an attempt onto result categories and per-dimension
results — a boolean "correct" alone is never enough (spec 11.1/11.2).

Help flags affect the category:
- revealed  → ``revealed`` (never punished as a wrong answer, spec AC05)
- options_shown / hint on a correct answer → ``correct_assisted`` (spec AC04)
Network/provider failures and unavailable media are handled by the caller,
not invented here.
"""
from dataclasses import dataclass

from . import normalization as N

# Dimension statuses
CORRECT = "correct"
WRONG = "wrong"
MISSING = "missing"
SOFT_ERROR = "soft_error"
NOT_ASSESSED = "not_assessed"

# Result categories (spec 11.1)
CORRECT_INDEPENDENT = "correct_independent"
CORRECT_ASSISTED = "correct_assisted"
PARTIALLY_CORRECT = "partially_correct"
INCORRECT = "incorrect"
REVEALED = "revealed"
PENDING_EVALUATION = "pending_evaluation"

ARTICLES = {"der", "die", "das"}


@dataclass(frozen=True)
class Dimension:
    key: str  # meaning | article | spelling | word_order | register | morphology
    status: str
    note_fa: str = ""


@dataclass(frozen=True)
class GradingOutcome:
    category: str
    dimensions: tuple[Dimension, ...]
    feedback: dict  # {"title_fa", "body_fa", "correct_form_de", ...}


def _apply_help_flags(category: str, help_flags: dict) -> str:
    flags = help_flags or {}
    if flags.get("revealed"):
        # An explicit "show me the answer" is never graded as a wrong answer
        # (AC05) — seeing the correct form *is* the recorded outcome.
        return REVEALED
    if category in {CORRECT_INDEPENDENT, PARTIALLY_CORRECT}:
        if flags.get("options_shown") or flags.get("transcript_shown") or flags.get("hint"):
            return CORRECT_ASSISTED
    return category


def _answer_is_empty(answer: dict) -> bool:
    """An intentionally empty answer — the «نمی‌دانم» reveal path (AC05)."""
    kind = answer.get("type")
    if kind == "text":
        return not str(answer.get("value", "")).strip()
    if kind == "option":
        return not answer.get("option_id")
    if kind == "tokens":
        return not answer.get("order")
    return False


def _revealed_outcome(policy: dict) -> "GradingOutcome":
    return GradingOutcome(
        REVEALED,
        (Dimension("meaning", MISSING, "بدون تلاش — پاسخ نمایش داده شد."),),
        {
            "title_fa": "پاسخ نمایش داده شد.",
            "body_fa": "این پاسخ مستقل حساب نمی‌شود؛ اما جریمهٔ غلط هم ندارد.",
            "correct_form_de": policy.get("display_answer", ""),
        },
    )


def grade_with_policy(answer: dict, policy: dict, help_flags: dict | None = None) -> GradingOutcome:
    """Grade against an inline versioned policy (used by review items whose
    content is generated per card, not stored as curated exercise revisions)."""
    kind = policy.get("answer_kind")
    flags = help_flags or {}
    if flags.get("revealed") and _answer_is_empty(answer):
        # «نمی‌دانم — نمایش پاسخ»: no empty-answer error, recorded as revealed.
        return _revealed_outcome(policy)
    if kind == "text" and policy.get("free_text"):
        outcome = _grade_free_writing(answer, policy)
    elif kind == "text":
        outcome = _grade_text(answer, policy)
    elif kind == "option":
        outcome = _grade_inline_option(answer, policy)
    elif kind == "token_order":
        outcome = _grade_token_order(answer, policy)
    else:
        raise ValueError(f"پاسخ‌نامهٔ ناشناخته: answer_kind={kind!r}")
    category = _apply_help_flags(outcome.category, flags)
    if category != outcome.category:
        feedback = dict(outcome.feedback)
        feedback["assist_note_fa"] = {
            REVEALED: "پاسخ با نمایش جواب ثبت شد؛ این پاسخ مستقل حساب نمی‌شود.",
            CORRECT_ASSISTED: "پاسخ با کمک ثبت شد؛ برای شواهد مستقل باید بدون کمک جواب بدهی.",
        }.get(category, "")
        return GradingOutcome(category=category, dimensions=outcome.dimensions, feedback=feedback)
    return outcome


def _grade_inline_option(answer: dict, policy: dict) -> GradingOutcome:
    if answer.get("type") != "option":
        raise ValueError("نوع پاسخ باید option باشد.")
    if int(answer.get("option_id", -1)) == int(policy["correct_option"]):
        return GradingOutcome(
            CORRECT_INDEPENDENT,
            (Dimension("meaning", CORRECT),),
            {
                "title_fa": "درست بود.",
                "body_fa": policy.get("correct_note_fa", ""),
                "correct_form_de": policy.get("display_answer", ""),
            },
        )
    return GradingOutcome(
        INCORRECT,
        (Dimension("meaning", WRONG),),
        {
            "title_fa": "پاسخ درست نبود.",
            "body_fa": policy.get("wrong_note_fa", ""),
            "correct_form_de": policy.get("display_answer", ""),
        },
    )


def grade(revision, answer: dict, help_flags: dict | None = None, variant_index: int = 0) -> GradingOutcome:
    """Grade an attempt against a revision's versioned answer policy.

    ``answer`` is a validated payload: ``{"type": "text", "value": str}``,
    ``{"type": "option", "option_id": str}`` or ``{"type": "tokens", "order": [int]}``.
    ``variant_index`` selects an authored variant (0 = base surface): the
    variant's policy overrides merge over the base policy so a remediation
    session can present a *fresh* surface of the same skill (spec 13).
    """
    policy = revision.answer_policy.payload
    variants = policy.get("variants") or []
    if variant_index and variant_index <= len(variants):
        variant = variants[variant_index - 1]
        if isinstance(variant, dict) and isinstance(variant.get("policy"), dict):
            policy = {**policy, **variant["policy"]}
    kind = policy.get("answer_kind")
    flags = help_flags or {}
    if flags.get("revealed") and _answer_is_empty(answer):
        # «نمی‌دانم — نمایش پاسخ»: no empty-answer error, recorded as revealed.
        return _revealed_outcome(policy)
    if kind == "option":
        outcome = _grade_option(revision, answer, policy)
    elif kind == "token_order":
        outcome = _grade_token_order(answer, policy)
    elif kind == "text" and policy.get("free_text"):
        outcome = _grade_free_writing(answer, policy)
    elif kind == "text":
        outcome = _grade_text(answer, policy)
    else:
        raise ValueError(f"پاسخ‌نامهٔ ناشناخته: answer_kind={kind!r}")
    category = _apply_help_flags(outcome.category, flags)
    if category != outcome.category:
        note = {
            REVEALED: "پاسخ با نمایش جواب ثبت شد؛ این پاسخ مستقل حساب نمی‌شود.",
            CORRECT_ASSISTED: "پاسخ با کمک ثبت شد؛ برای شواهد مستقل باید بدون کمک جواب بدهی.",
        }.get(category, "")
        feedback = dict(outcome.feedback)
        feedback["assist_note_fa"] = note
        return GradingOutcome(category=category, dimensions=outcome.dimensions, feedback=feedback)
    return outcome


# ---------------------------------------------------------------- options


def _grade_option(revision, answer: dict, policy: dict) -> GradingOutcome:
    option = revision.options.filter(pk=answer.get("option_id")).first()
    if option is None:
        raise ValueError("گزینهٔ ارسالی به این تمرین تعلق ندارد.")
    if option.is_correct:
        dims = (Dimension("meaning", CORRECT),)
        feedback = {
            "title_fa": "درست بود.",
            "body_fa": policy.get("correct_note_fa", ""),
            "correct_form_de": policy.get("display_answer", ""),
        }
        return GradingOutcome(CORRECT_INDEPENDENT, dims, feedback)
    correct = revision.options.filter(is_correct=True).first()
    selected_text = option.content.get("de") or option.content.get("fa")
    option_notes = policy.get("wrong_option_notes_fa", {})
    feedback = {
        "title_fa": "پاسخ درست نبود.",
        "body_fa": option_notes.get(selected_text) or policy.get("wrong_note_fa", ""),
        "correct_form_de": (correct.content.get("de") or correct.content.get("fa") or policy.get("display_answer", ""))
        if correct else policy.get("display_answer", ""),
    }
    return GradingOutcome(INCORRECT, (Dimension("meaning", WRONG),), feedback)


# ------------------------------------------------------------ token order


def _grade_token_order(answer: dict, policy: dict) -> GradingOutcome:
    order = answer.get("order")
    if not isinstance(order, list):
        raise ValueError("ترتیب توکن‌ها ارسال نشده است.")
    expected = policy.get("correct_order")
    if not isinstance(expected, list) or sorted(order) != sorted(expected):
        raise ValueError("ترتیب ارسالی یک جایگشت معتبر نیست.")
    if order == list(expected):
        feedback = {
            "title_fa": "درست بود.",
            "body_fa": policy.get("correct_note_fa", ""),
            "correct_form_de": policy.get("display_answer", ""),
        }
        return GradingOutcome(CORRECT_INDEPENDENT, (Dimension("word_order", CORRECT),), feedback)
    feedback = {
        "title_fa": "ترتیب کلمات درست نبود.",
        "body_fa": policy.get("wrong_note_fa", ""),
        "correct_form_de": policy.get("display_answer", ""),
    }
    return GradingOutcome(INCORRECT, (Dimension("word_order", WRONG),), feedback)


# -------------------------------------------------------------------- text


def _grade_free_writing(answer: dict, policy: dict) -> GradingOutcome:
    """Record an open writing attempt without pretending it is auto-graded.

    The learner gets deterministic word-count/checklist feedback and a model
    answer after submitting; a human or optional AI review can happen later.
    This result must not feed FSRS or the mistakes notebook.
    """
    text = str(answer.get("value", "")).strip()
    if not text:
        raise ValueError("نوشته خالی است.")
    words = len(text.split())
    min_words = int(policy.get("min_words") or 0)
    checklist = [str(item) for item in (policy.get("checklist_fa") or []) if str(item).strip()]
    if min_words and words < min_words:
        body = f"نوشته ثبت شد، اما کوتاه‌تر از حداقل {min_words} واژه است ({words} واژه)."
    else:
        body = "نوشته ثبت شد. آن را با چک‌لیست و نمونهٔ پاسخ مقایسه کن."
    if checklist:
        body += " چک‌لیست: " + "؛ ".join(checklist)
    return GradingOutcome(
        PENDING_EVALUATION,
        (Dimension("writing", NOT_ASSESSED, "ارزیابی آزاد؛ نمرهٔ خودکار ندارد."),),
        {
            "title_fa": "نوشته ثبت شد.",
            "body_fa": body,
            "model_de": policy.get("model_de", ""),
            "checklist_fa": checklist,
            "word_count": words,
            "min_words": min_words,
        },
    )


def _text_key(value: str, policy: dict) -> str:
    text = N.normalize(value)
    if policy.get("terminal_punctuation_ok", True):
        text = N.strip_terminal_punctuation(text)
    return text


def _match_accepted(key: str, accepted: list[str], policy: dict) -> str | None:
    """Return the matching accepted variant, or None."""
    compare = N.lower_key if policy.get("case_insensitive", True) else (lambda s: s)
    for variant in accepted:
        candidate = N.normalize(variant)
        if policy.get("terminal_punctuation_ok", True):
            candidate = N.strip_terminal_punctuation(candidate)
        if compare(key) == compare(candidate):
            return candidate
    return None


def _suggest(value: str, accepted: list[str]) -> str:
    for variant in accepted:
        if N.is_minor_typo(value, N.normalize(variant)):
            return N.normalize(variant)
    return ""


def _article_dims_and_result(key: str, policy: dict) -> GradingOutcome:
    """Typed recall of a noun whose article is required (spec 8.3, AC19)."""
    req = policy["require_article"]
    article = req["article"].lower()
    lemma = N.normalize(req["lemma"])
    lemma_key = N.lower_key(lemma)
    raw = _text_key(key, policy)
    parts = raw.split(" ") if raw else []
    dims: list[Dimension] = []
    feedback: dict = {"correct_form_de": policy.get("display_answer", f"{article} {lemma}")}

    article_token = ""
    lemma_part = ""
    if parts and parts[0].lower() in ARTICLES:
        article_token = parts[0].lower()
        lemma_part = " ".join(parts[1:])
    else:
        lemma_part = raw

    # meaning dimension
    meaning_ok = N.lower_key(N.strip_terminal_punctuation(lemma_part)) == lemma_key
    if meaning_ok:
        dims.append(Dimension("meaning", CORRECT))
    else:
        dims.append(Dimension("meaning", WRONG))
        suggestion = _suggest(lemma_part, [lemma])
        feedback["body_fa"] = policy.get("wrong_note_fa", f"پاسخ درست: «{article} {lemma}».")
        if suggestion:
            feedback["body_fa"] += f" شاید منظورت «{suggestion}» بود؟"
        return GradingOutcome(INCORRECT, tuple(dims), feedback)

    # article dimension — an article mistake must not erase word evidence (spec 11.2)
    if not article_token:
        dims.append(Dimension("article", MISSING, "آرتیکل جا افتاد."))
        feedback["title_fa"] = "معنی درست بود؛ آرتیکل ناقص است."
        feedback["body_fa"] = f"آرتیکل این اسم «{article}» است: «{article} {lemma}»."
        return GradingOutcome(PARTIALLY_CORRECT, tuple(dims), feedback)
    if article_token != article:
        dims.append(Dimension("article", WRONG, f"آرتیکل درست: {article}"))
        feedback["title_fa"] = "آرتیکل غلط بود."
        feedback["body_fa"] = f"آرتیکل این اسم «{article}» است، نه «{article_token}»: «{article} {lemma}»."
        return GradingOutcome(PARTIALLY_CORRECT, tuple(dims), feedback)

    dims.append(Dimension("article", CORRECT))

    # capitalization of nouns is checked separately (spec 11.2)
    if lemma_part != lemma and lemma_part.lower() == lemma_key:
        dims.append(Dimension("spelling", SOFT_ERROR, "بزرگ‌نویسی اسم"))
        feedback["title_fa"] = "درست بود؛ یک نکتهٔ کوچک."
        feedback["body_fa"] = "اسم‌ها در آلمانی همیشه با حرف بزرگ شروع می‌شوند."
        return GradingOutcome(CORRECT_INDEPENDENT, tuple(dims), feedback)

    dims.append(Dimension("spelling", CORRECT))
    feedback["title_fa"] = "درست بود."
    feedback["body_fa"] = policy.get("correct_note_fa", "")
    return GradingOutcome(CORRECT_INDEPENDENT, tuple(dims), feedback)


_PATTERN_SLOT_MAX_WORDS = 3
_PATTERN_TRAILING_MAX_WORDS = 3
_PATTERN_SLOT_CEILING = 8


def _validate_cap(value, label: str) -> None:
    if value is None:
        return
    values = value if isinstance(value, list) else [value]
    for item in values:
        if not isinstance(item, int) or isinstance(item, bool) or item < 1:
            raise ValueError(f"{label} باید عدد صحیح مثبت باشد.")
        if item > _PATTERN_SLOT_CEILING:
            raise ValueError(f"{label} از سقف {_PATTERN_SLOT_CEILING} واژه بیشتر است.")


def validate_pattern(pattern: dict) -> None:
    """Reject an authored pattern that cannot be resolved unambiguously.

    Slots always fill the gaps between anchors. A trailing slot is allowed
    only when ``slots == anchors - 1``; more trailing slots need explicit
    ``slot_separators`` so the split point is never guessed. Raising here
    makes an authoring mistake loud instead of a silent never-match.
    """
    segments = pattern.get("segments") or []
    if not segments or any(
        not seg or any(not str(tok).strip() for tok in seg) for seg in segments
    ):
        raise ValueError("الگوی پاسخ باید دست‌کم یک بخش غیرخالی داشته باشد.")
    slots = pattern.get("slots")
    if slots is None:
        slots = len(segments) - 1
    if not isinstance(slots, int) or isinstance(slots, bool) or slots < 1:
        raise ValueError("تعداد جای خالی الگو نامعتبر است.")
    interior = len(segments) - 1
    if slots < interior:
        raise ValueError("تعداد جای خالی از تعداد بخش‌های ثابت کمتر است.")
    trailing_slots = slots - interior
    if trailing_slots > 1:
        separators = pattern.get("slot_separators") or []
        if len(separators) != trailing_slots - 1 or any(not sep for sep in separators):
            raise ValueError("برای بیش از یک جای خالی انتهایی، جداکنندهٔ صریح لازم است.")
    slot_cap = pattern.get("slot_max_words")
    if isinstance(slot_cap, list) and len(slot_cap) != interior:
        raise ValueError("طول slot_max_words با تعداد جای خالی میانی نمی‌خواند.")
    _validate_cap(slot_cap, "slot_max_words")
    _validate_cap(pattern.get("trailing_max_words"), "trailing_max_words")


_PATTERN_EDGE_PUNCTUATION = ".,!?;:؟…«»\"'„“”‚‘’()[]{}–—-"


def _clean_pattern_token(token: str) -> str:
    return token.strip(_PATTERN_EDGE_PUNCTUATION)


def _match_pattern(value: str, pattern: dict) -> list[list[str]] | None:
    """Match authored ``segments`` of fixed tokens with bounded free slots.

    Interior slots fill the gap before each next anchor; the trailing slot (if
    any) is bounded too. Bounds default to three words each and can be raised
    per pattern via ``slot_max_words`` / ``trailing_max_words``. Fixed tokens
    compare case-insensitively; slot contents are returned as typed. Returns
    the slot token lists on success, else None.
    """
    validate_pattern(pattern)
    text = N.strip_terminal_punctuation(N.normalize(value))
    parts = [_clean_pattern_token(part) for part in text.split()] if text else []
    parts = [part for part in parts if part]
    if not parts:
        return None
    segments = [[N.lower_key(tok) for tok in seg] for seg in pattern.get("segments", [])]
    slots = pattern.get("slots")
    if slots is None:
        slots = len(segments) - 1
    interior = len(segments) - 1
    trailing_slots = slots - interior
    slot_cap = pattern.get("slot_max_words", _PATTERN_SLOT_MAX_WORDS)
    slot_caps = slot_cap if isinstance(slot_cap, list) else [slot_cap] * interior
    trailing_cap = pattern.get("trailing_max_words", _PATTERN_TRAILING_MAX_WORDS)

    def match_at(pos: int, seg: list[str]) -> bool:
        if pos + len(seg) > len(parts):
            return False
        return all(N.lower_key(parts[pos + i]) == tok for i, tok in enumerate(seg))

    slot_words: list[list[str]] = []
    pos = 0
    for idx, seg in enumerate(segments):
        if not match_at(pos, seg):
            return None
        pos += len(seg)
        if idx == len(segments) - 1:
            break
        next_seg = segments[idx + 1]
        consumed: list[str] = []
        while pos < len(parts) and not match_at(pos, next_seg):
            consumed.append(parts[pos])
            pos += 1
            if len(consumed) > _PATTERN_SLOT_CEILING:
                return None
        if not consumed or len(consumed) > slot_caps[idx]:
            return None
        slot_words.append(consumed)

    if trailing_slots == 0:
        return slot_words if pos == len(parts) else None

    rest = parts[pos:]
    if not rest:
        return None
    if trailing_slots == 1:
        if len(rest) > trailing_cap:
            return None
        slot_words.append(rest)
    else:
        separators = pattern["slot_separators"]
        pieces: list[list[str]] = [[]]
        cursor = 0
        for sep in separators:
            found = -1
            for start in range(cursor, len(rest) - len(sep) + 1):
                if all(N.lower_key(rest[start + i]) == N.lower_key(tok) for i, tok in enumerate(sep)):
                    found = start
                    break
            if found < 0:
                return None
            pieces[-1].extend(rest[cursor:found])
            cursor = found + len(sep)
            pieces.append([])
        pieces[-1].extend(rest[cursor:])
        if len(pieces) != trailing_slots:
            return None
        for piece in pieces:
            if not piece or len(piece) > trailing_cap:
                return None
        slot_words.extend(pieces)
    return slot_words if len(slot_words) == slots else None


def _patterns_dims_and_result(key: str, policy: dict) -> GradingOutcome:
    feedback: dict = {"correct_form_de": policy.get("display_answer", "")}
    for pattern in policy.get("patterns", []):
        slots = _match_pattern(key, pattern)
        if slots is None:
            continue
        flat_slots = [word.lower() for slot in slots for word in slot]
        forbidden = [w.lower() for w in policy.get("forbidden_slot_words", [])]
        if forbidden and any(word in forbidden for word in flat_slots):
            feedback["title_fa"] = "ساختار جمله درست است؛ اما نمونه تازه نیست."
            feedback["body_fa"] = policy.get(
                "forbidden_note_fa", "این تکلیف نمونهٔ تازه می‌خواهد؛ نام/شهر مثال‌ها را تکرار نکن."
            )
            return GradingOutcome(
                INCORRECT,
                (Dimension("word_order", CORRECT), Dimension("meaning", WRONG, "تکرار نمونهٔ مثال")),
                feedback,
            )
        dims = [Dimension("word_order", CORRECT), Dimension("meaning", CORRECT)]
        body = policy.get("correct_note_fa", "")
        if policy.get("require_slot_capitalization", True) and any(
            word[:1].isalpha() and not word[:1].isupper() for slot in slots for word in slot
        ):
            dims.append(Dimension("spelling", SOFT_ERROR, "بزرگ‌نویسی نام/شهر"))
            body = (body + " " if body else "") + "نام و نام شهر در آلمانی با حرف بزرگ نوشته می‌شوند."
        feedback["title_fa"] = "درست بود."
        feedback["body_fa"] = body
        return GradingOutcome(CORRECT_INDEPENDENT, tuple(dims), feedback)

    # deterministic morphology notes for known near-misses (spec 27)
    morphology_notes: dict[str, str] = policy.get("morphology_notes", {})
    lowered = key.lower()
    for bad_prefix, note in morphology_notes.items():
        if lowered.startswith(bad_prefix):
            feedback["title_fa"] = "جمله ساخته نشد؛ اما معنی درستی را می‌خواستی."
            feedback["body_fa"] = note
            dims = (Dimension("morphology", WRONG, note), Dimension("meaning", CORRECT))
            return GradingOutcome(INCORRECT, dims, feedback)

    feedback["title_fa"] = "پاسخ با الگوی خواسته‌شده مطابق نبود."
    feedback["body_fa"] = policy.get("wrong_note_fa", "به الگوی داخل prompt دوباره نگاه کن و دوباره بنویس.")
    return GradingOutcome(INCORRECT, (Dimension("word_order", WRONG),), feedback)


def _grade_text(answer: dict, policy: dict) -> GradingOutcome:
    if answer.get("type") != "text":
        raise ValueError("نوع پاسخ باید text باشد.")
    value = answer.get("value", "")
    key = _text_key(value, policy)
    if not key:
        raise ValueError("پاسخ خالی قابل ارزیابی نیست.")

    # typed recall of a noun with a required article → per-dimension result
    if policy.get("require_article"):
        return _article_dims_and_result(key, policy)

    # guided production with authored patterns
    if policy.get("patterns"):
        return _patterns_dims_and_result(key, policy)

    accepted = policy.get("accepted", [])
    matched = _match_accepted(key, accepted, policy)
    register = policy.get("register") or {}
    wrong_register_variants = register.get("wrong_register_variants", [])

    feedback: dict = {
        "correct_form_de": policy.get("display_answer", accepted[0] if accepted else ""),
        "body_fa": "",
    }
    if matched is None:
        for variant in wrong_register_variants:
            if _match_accepted(key, [variant], policy) is not None:
                feedback["title_fa"] = "فرم آلمانی درست است؛ اما با موقعیت خواسته‌شده نمی‌خواند."
                feedback["body_fa"] = register.get(
                    "wrong_register_note_fa", "به فرم دوستانه/رسمی درخواست‌شده در prompt دقت کن."
                )
                dims = (Dimension("register", WRONG), Dimension("meaning", CORRECT))
                return GradingOutcome(INCORRECT, dims, feedback)
        feedback["title_fa"] = "پاسخ درست نبود."
        feedback["body_fa"] = policy.get("wrong_note_fa", f"پاسخ درست: «{feedback['correct_form_de']}».")
        suggestion = _suggest(value, accepted)
        if suggestion:
            feedback["body_fa"] += f" شاید منظورت «{suggestion}» بود؟"
        dims = (Dimension("meaning", WRONG),)
        return GradingOutcome(INCORRECT, dims, feedback)

    dims = [Dimension("meaning", CORRECT)]
    if register.get("accepted_note_fa"):
        dims.append(Dimension("register", CORRECT, register.get("accepted_note_fa", "")))
    feedback["title_fa"] = "درست بود."
    feedback["body_fa"] = policy.get("correct_note_fa", "")
    return GradingOutcome(CORRECT_INDEPENDENT, tuple(dims), feedback)
