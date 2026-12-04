"""Constrained ordering invariants for vocabulary step plans."""
from apps.learning import sequencing


def _plan(n, *, fillers=False):
    rng = sequencing.new_rng()
    keys = [f"w{index}" for index in range(n)]
    practices = {key: [0, *rng.sample(range(1, 6), 5)] for key in keys}
    filler_items = [] if n >= 3 or not fillers else [(f"f{index}", index % 6) for index in range(4)]
    lead = n if n <= 3 else 2
    return keys, sequencing.order_practice(
        keys, practices, rng=rng, min_gap=2, fillers=filler_items, lead=lead,
    )


def test_every_word_gets_each_variant_after_its_card():
    for n in (1, 2, 3, 8):
        for _ in range(40):
            keys, items = _plan(n, fillers=True)
            seen = {key: [] for key in keys}
            card_at = {}
            first_practice = {}
            for position, (kind, key, variant) in enumerate(items):
                if kind == "card":
                    card_at.setdefault(key, position)
                elif key in seen:
                    seen[key].append(variant)
                    first_practice.setdefault(key, position)
            assert all(sorted(variants) == list(range(6)) for variants in seen.values())
            assert all(card_at[key] < first_practice[key] for key in keys)


def test_repeats_stay_spaced_and_never_adjacent():
    for n in (1, 2, 3, 8):
        for _ in range(40):
            _, items = _plan(n, fillers=True)
            last_question = {}
            previous = None
            previous_variant = None
            for position, (kind, key, variant) in enumerate(items):
                if kind != "practice":
                    continue
                if n == 1:
                    assert (key, variant) != (previous, previous_variant)
                else:
                    assert key != previous
                if n >= 3 and key in last_question:
                    assert position - last_question[key] - 1 >= 2
                last_question[key] = position
                previous, previous_variant = key, variant


def test_lead_word_introductions_are_not_mechanically_ordered():
    orders = set()
    for _ in range(12):
        keys, items = _plan(8)
        orders.add(tuple(key for kind, key, _ in items if kind == "card"))
    assert len(orders) > 1
