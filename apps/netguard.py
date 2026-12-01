"""Outbound target guards shared by push delivery and the AI client.

Push endpoints and AI base URLs become server-side outbound requests, so
user- or admin-controlled hosts must resolve to public addresses; push
endpoints must additionally belong to a known push service.
"""
import ipaddress
import socket


def is_forbidden_ip(value: str) -> bool:
    """True for IP literals that are not globally routable. Hostnames → False."""
    try:
        ip = ipaddress.ip_address((value or "").strip())
    except ValueError:
        return False
    return not ip.is_global


def host_resolves_public(host: str) -> bool:
    """False unless every address the host resolves to is globally routable."""
    host = (host or "").strip().lower()
    if not host:
        return False
    try:
        infos = socket.getaddrinfo(host, None)
    except (socket.gaierror, UnicodeError):
        return False
    addresses = {info[4][0] for info in infos if info[4]}
    if not addresses:
        return False
    return all(not is_forbidden_ip(address) for address in addresses)


def host_in_allowlist(host: str, allowlist) -> bool:
    """Exact match, or dot-suffix match for entries starting with ``.``."""
    host = (host or "").strip().rstrip(".").lower()
    if not host:
        return False
    for entry in allowlist or ():
        entry = (entry or "").strip().rstrip(".").lower()
        if not entry:
            continue
        if entry.startswith("."):
            if host.endswith(entry) or host == entry[1:]:
                return True
        elif host == entry:
            return True
    return False
