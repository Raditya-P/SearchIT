"""Opt-in encrypted DNS: what it replaces, and what it must leave alone."""

import json
import socket

import pytest

from lib import public_host

BLOCK_PAGE, REAL = "202.3.218.137", "104.18.34.205"


def answer(address, port=443):
    family = socket.AF_INET6 if ":" in address else socket.AF_INET
    sockaddr = (address, port, 0, 0) if family == socket.AF_INET6 else (address, port)
    return (family, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", sockaddr)


@pytest.fixture
def dns(monkeypatch):
    """Install over a fake system resolver; yields the system table, the
    encrypted table, and the list of names the encrypted resolver was asked."""
    system, encrypted, asked = {}, {}, []

    def fake_system(host, port, family=0, type=0, proto=0, flags=0):
        if public_host._parse_ip_literal(host) is not None:
            return [answer(host, port)]
        if host not in system:
            raise socket.gaierror(11001, "getaddrinfo failed")
        return [answer(address, port) for address in system[host]]

    def fake_query(provider, name, family):
        asked.append((provider, name, family))
        return encrypted.get((name, family), ())

    monkeypatch.setattr(socket, "getaddrinfo", fake_system)
    monkeypatch.setattr(public_host, "_query_encrypted_dns", fake_query)
    monkeypatch.setattr(public_host, "_hosts_file_names", lambda: frozenset({"x.com"}))
    monkeypatch.setattr(public_host, "_system_getaddrinfo", None)
    restore = public_host.use_encrypted_dns("cloudflare")
    yield system, encrypted, asked
    restore()
    assert socket.getaddrinfo is fake_system


def addresses(host):
    return [item[4][0] for item in socket.getaddrinfo(host, 443, 0, socket.SOCK_STREAM)]


def test_a_block_page_answer_is_replaced(dns):
    system, encrypted, _ = dns
    # The provider seen in the field answers with its block page and ::1.
    system["polymarket.com"] = [BLOCK_PAGE, "::1"]
    encrypted["polymarket.com", socket.AF_INET] = (REAL,)
    assert addresses("polymarket.com") == [REAL]
    assert socket.getaddrinfo("polymarket.com", 443)[0][4] == (REAL, 443)


def test_a_name_the_provider_says_does_not_exist_is_recovered(dns):
    _, encrypted, _ = dns
    encrypted["blocked.example.org", socket.AF_INET] = (REAL,)
    assert addresses("blocked.example.org") == [REAL]


def test_hosts_file_entries_are_respected(dns):
    _, encrypted, asked = dns
    encrypted["x.com", socket.AF_INET] = (REAL,)
    with pytest.raises(socket.gaierror):
        addresses("x.com")
    assert asked == []


@pytest.mark.parametrize("host", ["searxng", "nas.local", "db.internal", "localhost", "192.168.1.5", "1.1.1.1"])
def test_local_names_and_addresses_never_leave_the_computer(dns, host):
    system, _, asked = dns
    system[host] = ["192.168.1.5"]
    addresses(host)
    assert asked == []


def test_a_private_answer_is_kept(dns):
    system, encrypted, asked = dns
    system["search.acme.com"] = ["10.0.0.7"]
    encrypted["search.acme.com", socket.AF_INET] = (REAL,)
    assert addresses("search.acme.com") == ["10.0.0.7"]
    assert asked == []


def test_a_failed_lookup_keeps_the_system_answer_or_error(dns):
    system, _, _ = dns
    system["reddit.com"] = ["151.101.1.140"]
    assert addresses("reddit.com") == ["151.101.1.140"]
    with pytest.raises(socket.gaierror):
        addresses("nowhere.example.org")


def test_answers_are_cached_and_ipv6_is_the_second_choice(dns):
    system, encrypted, asked = dns
    system["v6.example.org"] = [BLOCK_PAGE]
    encrypted["v6.example.org", socket.AF_INET6] = ("2606:4700::6812:22cd",)
    assert addresses("v6.example.org") == ["2606:4700::6812:22cd"]
    before = [item for item in asked if item[2] == socket.AF_INET6]
    addresses("v6.example.org")
    assert [item for item in asked if item[2] == socket.AF_INET6] == before


def test_public_only_connections_still_refuse_private_addresses(dns):
    system, _, _ = dns
    system["evil.example.org"] = ["127.0.0.1"]
    with pytest.raises(public_host.NonPublicAddressError):
        public_host.resolve_public_addresses("evil.example.org", 443)


class FakeConnection:
    status, body, seen = 200, b"", []

    def __init__(self, host, timeout):
        self.seen.append((host, timeout))

    def request(self, method, path, headers):
        self.seen.append((method, path))

    def getresponse(self):
        return self

    def read(self, limit):
        return self.body[:limit]

    def close(self):
        pass


@pytest.mark.parametrize(("status", "body", "expected"), [
    (200, json.dumps({"Status": 0, "Answer": [
        {"type": 5, "data": "alias.example.org."}, {"type": 1, "data": REAL}, {"type": 1, "data": "10.0.0.1"},
        {"type": 1, "data": "127.0.0.1"},
    ]}).encode(), (REAL,)),
    (200, json.dumps({"Status": 3}).encode(), ()),
    (200, b"not json", ()),
    (200, b"[]", ()),
    (200, json.dumps({"Answer": [{"type": 1, "data": "not-an-ip"}]}).encode(), ()),
    (200, b"x" * (public_host._DNS_MAX_BYTES + 5), ()),
    (503, b"{}", ()),
])
def test_only_public_addresses_from_a_valid_reply_are_used(monkeypatch, status, body, expected):
    monkeypatch.setattr(FakeConnection, "status", status)
    monkeypatch.setattr(FakeConnection, "body", body)
    monkeypatch.setattr(FakeConnection, "seen", [])
    monkeypatch.setattr(public_host.http.client, "HTTPSConnection", FakeConnection)
    assert public_host._query_encrypted_dns("cloudflare", "polymarket.com", socket.AF_INET) == expected
    assert FakeConnection.seen[0][0] == "1.1.1.1"


def test_the_setting_is_off_by_default_and_validated():
    assert public_host.dns_choice(None) == public_host.dns_choice("") == "system"
    assert public_host.dns_choice(" Cloudflare ") == "cloudflare"
    with pytest.raises(ValueError, match="SEARCHIT_RESEARCH_DNS"):
        public_host.dns_choice("myisp")
