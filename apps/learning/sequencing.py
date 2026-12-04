"""Constrained, randomized ordering helpers for session plans.

Sessions persist their activity rows once, so a random order chosen here is
stable for the life of a session. Constraints keep the plan pedagogically
sound: a word card precedes its first question, the same word is not asked
again within ``min_gap`` items, and every variant of a word is used once.
"""

import random
import re


def new_rng():
    return random.Random(random.SystemRandom().getrandbits(64))


def normalize_text(value):
    value = (value or "").casefold().replace("\u200c", " ")
    return " ".join(re.sub(r"\s+", " ", value).split())


def fingerprint(kind, title="", source="", options=(), answer=""):
    return (kind or "", normalize_text(title), source or "", tuple(options or ()), answer or "")


def order_practice(cards, practices, *, rng, min_gap=2, fillers=(), lead=2):
    """Return ``(kind, key, variant)`` tuples for cards plus practice items.

    ``cards`` is an iterable of keys that get a teaching card before their
    first question. ``practices`` maps key -> list of variants to ask.
    ``fillers`` is an optional list of ``(key, variant)`` items used to space
    repeats when a step only has one or two new words.
    """
    card_list = list(dict.fromkeys(cards))
    rng.shuffle(card_list)
    queues = {key: list(variants) for key, variants in practices.items()}
    done = {key: 0 for key in queues}
    card_pos = {}
    last_pos = {}
    pending_cards = list(card_list)
    fillers = list(fillers)
    rng.shuffle(fillers)
    filler_keys = {key for key, _ in fillers}
    result = []
    pos = 0

    def emit_card():
        nonlocal pos
        key = pending_cards.pop(0)
        card_pos.setdefault(key, pos)
        result.append(("card", key, None))
        pos += 1

    def gap_blocked(key):
        last = last_pos.get(key)
        if last is not None:
            return pos - last <= min_gap
        if key not in card_pos:
            return key not in filler_keys
        return pos - card_pos[key] < 2

    for _ in range(min(lead, len(pending_cards))):
        emit_card()

    questions_since_card = 0
    while any(queues.values()) or pending_cards or fillers:
        available = [key for key in queues if queues[key]]
        eligible = [key for key in available if not gap_blocked(key)]

        if pending_cards and (not eligible or questions_since_card >= 2):
            emit_card()
            questions_since_card = 0
            continue
        if not eligible:
            usable = [item for item in fillers if not gap_blocked(item[0])]
            if usable:
                key, variant = usable[0]
                fillers.remove((key, variant))
            elif fillers:
                key, variant = fillers.pop(0)
            elif available:
                key = max(available, key=lambda item: pos - last_pos.get(item, card_pos.get(item, -2)))
                variant = queues[key].pop(0)
                last_pos[key] = pos
                done[key] += 1
                result.append(("practice", key, variant))
                pos += 1
                questions_since_card += 1
                continue
            else:
                break
            last_pos[key] = pos
            done[key] = done.get(key, 0) + 1
            result.append(("practice", key, variant))
            pos += 1
            questions_since_card += 1
            continue

        least = min(done[key] for key in eligible)
        pool = [key for key in eligible if done[key] == least]
        key = rng.choice(pool)
        variant = queues[key].pop(0)
        last_pos[key] = pos
        done[key] += 1
        result.append(("practice", key, variant))
        pos += 1
        questions_since_card += 1

    for key, variant in fillers:
        result.append(("practice", key, variant))
    return result


def dedupe_adjacent(items, key_fn):
    """Swap adjacent identical exercises with a later exercise of another key.

    Teaching cards are never moved, so the card-before-question invariant is
    preserved. Used as a safety net after all planners have run.
    """
    items = list(items)
    for index in range(len(items) - 1):
        key = key_fn(items[index])
        if key is None or key_fn(items[index + 1]) != key:
            continue
        for later in range(index + 2, len(items)):
            if key_fn(items[later]) in (None, key):
                continue
            if later + 1 < len(items) and key_fn(items[later + 1]) == key_fn(items[later]):
                continue
            items[index + 1], items[later] = items[later], items[index + 1]
            break
    return items
