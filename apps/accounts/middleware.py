"""Per-request timezone activation (spec 12.2/16.2).

Review timestamps are stored in UTC; the *local* day (streak, mistakes
resolution policy, weekly tables) must follow the learner's own timezone,
not the server's. The ``User.timezone`` field (default Asia/Tehran) is
activated here so ``timezone.localdate()`` resolves to the learner's day.
"""
from django.utils import timezone


class UserTimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = getattr(request, "user", None)
        if user is not None and user.is_authenticated and user.timezone:
            timezone.activate(user.timezone)
        else:
            timezone.deactivate()
        return self.get_response(request)
