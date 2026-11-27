"""Read assembly for the review queue page and ``GET /api/v1/reviews/``.

No writes and no GET side effects. Items keep the ``card`` object for the
page template; serializers must drop it (and it never carries answer keys).
"""
from django.db.models import Count, Q

from . import services
from .models import ReviewDirection

_DIRECTIONS = frozenset(ReviewDirection.values)


def review_queue_data(user, direction=None):
    # Untrusted query param: unknown values are ignored, never an error.
    direction = direction if direction in _DIRECTIONS else None

    due = services.due_cards(user)
    if direction is not None:
        due = due.filter(direction=direction)
    cards = list(due[:50])
    details = services.review_target_details(cards)
    items = [
        {
            "card": card,
            "id": str(card.id),
            "direction": card.direction,
            "direction_label": card.get_direction_display(),
            "meaning_fa": details.get(card.id, {}).get("meaning_fa", ""),
            "base_form": details.get(card.id, {}).get("base_form", ""),
        }
        for card in cards
    ]
    all_due = services.due_cards(user)
    counts = all_due.aggregate(
        total=Count("id"),
        recognition=Count("id", filter=Q(direction=ReviewDirection.RECOGNITION)),
        production=Count("id", filter=Q(direction=ReviewDirection.PRODUCTION)),
    )
    return {
        "items": items,
        "total_due": counts["total"],
        "recognition_count": counts["recognition"],
        "production_count": counts["production"],
        "direction": direction or "",
    }
