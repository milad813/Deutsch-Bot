import socket

from apps import netguard


def test_forbidden_ip_detects_non_public_literals():
    assert netguard.is_forbidden_ip("127.0.0.1")
    assert netguard.is_forbidden_ip("10.0.0.5")
    assert netguard.is_forbidden_ip("192.168.1.1")
    assert netguard.is_forbidden_ip("169.254.169.254")
    assert netguard.is_forbidden_ip("100.64.0.1")
    assert netguard.is_forbidden_ip("::1")
    assert netguard.is_forbidden_ip("fd00::1")


def test_forbidden_ip_allows_public_literals_and_hostnames():
    assert not netguard.is_forbidden_ip("93.184.216.34")
    assert not netguard.is_forbidden_ip("example.com")
    assert not netguard.is_forbidden_ip("")


def test_host_in_allowlist_exact_and_suffix():
    hosts = ["fcm.googleapis.com", ".push.services.mozilla.com"]
    assert netguard.host_in_allowlist("fcm.googleapis.com", hosts)
    assert not netguard.host_in_allowlist("evil-fcm.googleapis.com", hosts)
    assert netguard.host_in_allowlist("updates.push.services.mozilla.com", hosts)
    assert netguard.host_in_allowlist("push.services.mozilla.com", hosts)
    assert not netguard.host_in_allowlist("push.services.mozilla.com.evil.example", hosts)
    assert not netguard.host_in_allowlist("", hosts)


def _info(address):
    return (socket.AF_INET, socket.SOCK_STREAM, 6, "", (address, 0))


def test_host_resolves_public_requires_every_address_public(monkeypatch):
    monkeypatch.setattr(netguard.socket, "getaddrinfo", lambda host, port: [_info("93.184.216.34")])
    assert netguard.host_resolves_public("example.com")

    monkeypatch.setattr(netguard.socket, "getaddrinfo", lambda host, port: [_info("10.0.0.7")])
    assert not netguard.host_resolves_public("internal.example")

    monkeypatch.setattr(
        netguard.socket, "getaddrinfo",
        lambda host, port: [_info("93.184.216.34"), _info("127.0.0.1")],
    )
    assert not netguard.host_resolves_public("rebind.example")

    def broken(host, port):
        raise socket.gaierror("nope")

    monkeypatch.setattr(netguard.socket, "getaddrinfo", broken)
    assert not netguard.host_resolves_public("missing.example")
    assert not netguard.host_resolves_public("")
