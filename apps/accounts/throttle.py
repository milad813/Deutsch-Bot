"""Small cache-backed throttle used by login and API mutations.

The cache backend is Django's configured ``CACHES`` (LocMem in dev/tests,
Redis in production). Counters are best-effort: a cache flush only resets the
window, it never blocks a legitimate request.
"""
from django.core.cache import cache


def _key(scope: str, identifier: str) -> str:
    return f"throttle:{scope}:{identifier}"


def too_many(scope: str, identifier: str, *, limit: int, window: int) -> bool:
    if not limit or limit <= 0:
        return False
    return cache.get(_key(scope, identifier), 0) >= limit


def record(scope: str, identifier: str, *, window: int) -> int:
    key = _key(scope, identifier)
    if cache.add(key, 1, window):
        return 1
    try:
        return cache.incr(key)
    except ValueError:
        cache.set(key, 1, window)
        return 1


def clear(scope: str, identifier: str) -> None:
    cache.delete(_key(scope, identifier))


def identifier_for(request, *, username: str = "") -> str:
    ip = request.META.get("REMOTE_ADDR", "")
    return f"{ip}:{username[:80]}" if username else ip
