"""Small cache-backed throttle used by login and API mutations.

The cache backend is Django's configured ``CACHES`` (LocMem in dev/tests,
Redis when ``DJANGO_CACHE_URL`` is set in production). Counters are best-effort:
a cache flush only resets the window, it never blocks a legitimate request.
"""
import ipaddress

from django.conf import settings
from django.core.cache import cache


def _key(scope: str, identifier: str) -> str:
    return f"throttle:{scope}:{identifier}"


def _parse_ip(value: str):
    try:
        return ipaddress.ip_address((value or "").strip())
    except ValueError:
        return None


def _trusted_networks():
    networks = []
    for raw in getattr(settings, "TRUSTED_PROXY_IPS", []):
        try:
            networks.append(ipaddress.ip_network(raw, strict=False))
        except ValueError:
            continue
    return networks


def client_ip(request) -> str:
    """Client address; honors X-Forwarded-For only from trusted proxy hops."""
    peer_raw = request.META.get("REMOTE_ADDR", "")
    peer = _parse_ip(peer_raw)
    if peer is None:
        return peer_raw
    networks = _trusted_networks()
    if not any(peer in network for network in networks):
        return str(peer)
    forwarded = (request.META.get("HTTP_X_FORWARDED_FOR") or "").split(",")
    for raw in reversed(forwarded):
        hop = _parse_ip(raw)
        if hop is None:
            continue
        if any(hop in network for network in networks):
            continue
        return str(hop)
    return str(peer)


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
    ip = client_ip(request)
    return f"{ip}:{username[:80]}" if username else ip
