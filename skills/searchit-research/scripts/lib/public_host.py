"""Public-host checks for fetching addresses taken from remote content.

``lib/http.py`` follows any redirect and resolves any name. A lane that
fetches an address it read from a page, a sitemap or a guess about a
company's site uses these checks so that remote content cannot point it at a
service on the user's own network: the address must be http(s), on the site
the lane meant to read, and every address its name resolves to must be a
public one. ``redirect_guard`` gives the same check to ``http.get_text`` so a
redirect is refused before it is followed.
"""

from __future__ import annotations

import functools
import http.client
import ipaddress
import json
import os
import socket
import threading
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlencode, urlparse


def _host_of(url: str) -> str:
    try:
        parsed = urlparse(url if "://" in url else f"https://{url}")
    except ValueError:
        return ""
    if parsed.username is not None or parsed.password is not None:
        return ""
    return (parsed.hostname or "").rstrip(".").lower()


def _parse_ip_literal(name: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    bare = name.split("%", 1)[0]
    try:
        return ipaddress.ip_address(bare)
    except ValueError:
        pass
    try:
        packed = socket.inet_aton(bare)
    except OSError:
        return None
    return ipaddress.IPv4Address(packed)


def _same_site(host: str, site_host: str) -> bool:
    base = site_host.rstrip(".").lower().removeprefix("www.")
    cand = host.rstrip(".").lower().removeprefix("www.")
    if not base or not cand:
        return False
    if _parse_ip_literal(base) is not None or _parse_ip_literal(cand) is not None:
        return cand == base
    return cand == base or cand.endswith("." + base)


_NAT64_WELL_KNOWN = ipaddress.IPv6Network("64:ff9b::/96")
_NAT64_LOCAL = ipaddress.IPv6Network("64:ff9b:1::/48")


def _is_public_ip(address: ipaddress.IPv4Address | ipaddress.IPv6Address) -> bool:
    if (
        not address.is_global
        or address.is_multicast
        or address.is_private
        or address.is_loopback
        or address.is_link_local
        or address.is_reserved
        or address.is_unspecified
    ):
        return False
    if isinstance(address, ipaddress.IPv6Address):
        for embedded in (
            address.ipv4_mapped,
            address.sixtofour,
            address.teredo[1] if address.teredo else None,
        ):
            if embedded is not None and not _is_public_ip(embedded):
                return False
        if address in _NAT64_WELL_KNOWN or address in _NAT64_LOCAL:
            embedded = ipaddress.IPv4Address(int(address) & 0xFFFFFFFF)
            if not _is_public_ip(embedded):
                return False
    return True


def is_public_address_syntax(url: str) -> bool:
    """Zero-DNS check: ``url`` is http(s) with no userinfo, not localhost, and
    not a non-public IP literal."""
    if not isinstance(url, str) or not url or url != url.strip():
        return False
    if any(ch.isspace() or ord(ch) < 0x20 or ord(ch) == 0x7F for ch in url):
        return False
    try:
        parsed = urlparse(url)
        _ = parsed.port
    except ValueError:
        return False
    if parsed.scheme.lower() not in ("http", "https"):
        return False
    if parsed.username is not None or parsed.password is not None:
        return False
    name = (parsed.hostname or "").rstrip(".").lower()
    if not name or name == "localhost" or name.endswith(".localhost"):
        return False
    ip = _parse_ip_literal(name)
    if ip is not None:
        return _is_public_ip(ip)
    return True


class NonPublicAddressError(OSError):
    """Raised when a host resolves to (or is) a non-public IP address."""


def resolve_public_addresses(host: str, port: int) -> list[tuple]:
    """Resolve ``host`` fresh (never cached) and return TCP addrinfo tuples
    only if every resolved address is public; otherwise raise
    :class:`NonPublicAddressError`."""
    bare = (host or "").strip()
    if bare.startswith("[") and bare.endswith("]"):
        bare = bare[1:-1]
    bare = bare.rstrip(".").lower()
    if not bare or bare == "localhost" or bare.endswith(".localhost"):
        raise NonPublicAddressError("refused non-public address")
    literal = _parse_ip_literal(bare)
    if literal is not None:
        if not _is_public_ip(literal):
            raise NonPublicAddressError("refused non-public address")
        family = socket.AF_INET6 if isinstance(literal, ipaddress.IPv6Address) else socket.AF_INET
        sockaddr = (str(literal), port, 0, 0) if family == socket.AF_INET6 else (str(literal), port)
        return [(family, socket.SOCK_STREAM, socket.IPPROTO_TCP, "", sockaddr)]
    answers = socket.getaddrinfo(bare, port, 0, socket.SOCK_STREAM)
    if not answers:
        raise NonPublicAddressError("refused non-public address")
    verified: list[tuple] = []
    for family, socktype, proto, canonname, sockaddr in answers:
        try:
            ip = ipaddress.ip_address(sockaddr[0].split("%", 1)[0])
        except ValueError as exc:
            raise NonPublicAddressError("refused non-public address") from exc
        if not _is_public_ip(ip):
            raise NonPublicAddressError("refused non-public address")
        verified.append((family, socktype, proto, canonname, sockaddr))
    return verified


def public_any_url(url: str, *, resolves: Callable[[str], bool] | None = None) -> bool:
    """Whether ``url`` is an http(s) address with no userinfo whose host is a
    public IP or resolves exclusively to public IPs (any site, uncached)."""
    if not is_public_address_syntax(url):
        return False
    name = (urlparse(url).hostname or "").rstrip(".").lower()
    ip = _parse_ip_literal(name)
    if ip is not None:
        return _is_public_ip(ip)
    if resolves is not None:
        return resolves(name)
    try:
        return bool(resolve_public_addresses(name, 80))
    except (OSError, UnicodeError):
        return False


def public_url(url: str, host: str, *, resolves: Callable[[str], bool] | None = None) -> bool:
    """Whether ``url`` is an http(s) address on the site of ``host`` whose host
    is a name, not an address on a private, loopback or reserved network.

    ``resolves`` decides whether a name resolves only to public addresses;
    it defaults to ``resolves_public``.
    """
    if not is_public_address_syntax(url):
        return False
    name = (urlparse(url).hostname or "").rstrip(".").lower()
    if not _same_site(name, host):
        return False
    ip = _parse_ip_literal(name)
    if ip is not None:
        return _is_public_ip(ip)
    return (resolves or resolves_public)(name)


@functools.lru_cache(maxsize=256)
def resolves_public(name: str) -> bool:
    """Whether every address ``name`` resolves to is a public one. A name that
    points at a private network (an internal subdomain) is not fetched; a
    name that does not resolve is not either."""
    try:
        answers = socket.getaddrinfo(name, None, type=socket.SOCK_STREAM)
    except (OSError, UnicodeError):
        return False
    addresses = set()
    for answer in answers:
        try:
            addresses.add(ipaddress.ip_address(answer[4][0].split("%", 1)[0]))
        except ValueError:
            return False
    return bool(addresses) and all(_is_public_ip(address) for address in addresses)


def redirect_guard(url: str, *, resolves: Callable[[str], bool] | None = None) -> Callable[[str], bool]:
    """The redirect check for a fetch of ``url``: it may be redirected only to
    an address on the same site that is not on a private network."""
    host = _host_of(url)
    return lambda target: public_url(target, host, resolves=resolves)


# --- Encrypted DNS (opt-in) --------------------------------------------------
#
# Some internet providers answer a name with the address of their own block
# page. TLS then fails, and the source looks down. With
# ``SEARCHIT_RESEARCH_DNS`` set, the engine asks the chosen public resolver over
# HTTPS instead. Only the address lookup changes: the TLS certificate is still
# checked against the real host name, so a wrong answer cannot pose as a source.

# Addressed by IP, so the provider's resolver is not needed to reach them. Both
# operators publish certificates that are valid for these addresses.
_DNS_ENDPOINTS = {
    "cloudflare": ("1.1.1.1", "/dns-query"),
    "google": ("8.8.8.8", "/resolve"),
}
DNS_VALUES = ("system", *_DNS_ENDPOINTS)
_DNS_TIMEOUT = 5.0
_DNS_MAX_BYTES = 64 * 1024
_DNS_TYPES = {socket.AF_INET: ("A", 1), socket.AF_INET6: ("AAAA", 28)}
_system_getaddrinfo: Callable[..., list[tuple]] | None = None


def dns_choice(raw: Any) -> str:
    """The configured resolver name, or ``ValueError`` for an unknown one."""
    value = str(raw or "system").strip().lower()
    if value not in DNS_VALUES:
        raise ValueError(f"Invalid SEARCHIT_RESEARCH_DNS: {raw!r}; expected one of {', '.join(DNS_VALUES)}")
    return value


def _hosts_file_names() -> frozenset[str]:
    """Names the computer's own hosts file decides. Those entries are a choice
    made on this computer, so encrypted DNS never overrides them."""
    if os.name == "nt":
        path = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32" / "drivers" / "etc" / "hosts"
    else:
        path = Path("/etc/hosts")
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return frozenset()
    names: set[str] = set()
    for line in text.splitlines():
        names.update(name.rstrip(".").lower() for name in line.split("#", 1)[0].split()[1:])
    return frozenset(names)


def _query_encrypted_dns(provider: str, name: str, family: int) -> tuple[str, ...]:
    """Public addresses of ``name`` from ``provider``; empty on any failure."""
    address, path = _DNS_ENDPOINTS[provider]
    label, code = _DNS_TYPES[family]
    connection = http.client.HTTPSConnection(address, timeout=_DNS_TIMEOUT)
    try:
        connection.request(
            "GET", f"{path}?{urlencode({'name': name, 'type': label})}", headers={"Accept": "application/dns-json"},
        )
        response = connection.getresponse()
        body = response.read(_DNS_MAX_BYTES + 1)
        if response.status != 200 or len(body) > _DNS_MAX_BYTES:
            return ()
        rows = json.loads(body).get("Answer") or []
        found = []
        for row in rows:
            if row.get("type") != code:
                continue
            ip = ipaddress.ip_address(row.get("data"))
            if _is_public_ip(ip):
                found.append(str(ip))
        return tuple(dict.fromkeys(found))
    except (OSError, http.client.HTTPException, ValueError, AttributeError, TypeError):
        return ()
    finally:
        connection.close()


def _only_private(answers: list[tuple]) -> bool:
    try:
        return not any(_is_public_ip(ipaddress.ip_address(item[4][0].split("%", 1)[0])) for item in answers)
    except ValueError:
        return True


def use_encrypted_dns(provider: str, *, log: Callable[[str], None] | None = None) -> Callable[[], None]:
    """Resolve public names through ``provider`` for the rest of this process.

    Left to the system resolver: IP addresses, names without a dot, names in
    the hosts file, and names it places on a private network. Any failure also
    keeps the system's answer. Child programs such as ``yt-dlp`` do their own
    lookups and are not affected. Returns a function that undoes the change.
    """
    global _system_getaddrinfo
    if provider not in _DNS_ENDPOINTS:
        raise ValueError(f"unknown encrypted DNS provider: {provider!r}")
    if _system_getaddrinfo is not None:
        return lambda: None
    system = socket.getaddrinfo
    hosts_file = _hosts_file_names()
    cache: dict[tuple[str, int], tuple[str, ...]] = {}
    lock = threading.Lock()

    def lookup(name: str, family: int) -> tuple[str, ...]:
        key = (name, family)
        with lock:
            if key in cache:
                return cache[key]
        found = _query_encrypted_dns(provider, name, family)
        with lock:
            if found:
                cache[key] = found
        return found

    def getaddrinfo(host: Any, port: Any, family: int = 0, type: int = 0, proto: int = 0, flags: int = 0) -> list[tuple]:
        name = host.decode("ascii", "replace") if isinstance(host, bytes) else host
        name = name.rstrip(".").lower() if isinstance(name, str) else ""
        if (
            "." not in name or not name.isascii() or name in hosts_file
            or name.endswith((".local", ".localhost", ".internal", ".lan"))
            or _parse_ip_literal(name) is not None
        ):
            return system(host, port, family, type, proto, flags)
        error: OSError | None = None
        try:
            answers = system(host, port, family, type, proto, flags)
        except socket.gaierror as exc:
            answers, error = [], exc
        if answers and _only_private(answers):
            return answers
        found: tuple[str, ...] = ()
        for wanted in ((family,) if family in _DNS_TYPES else (socket.AF_INET, socket.AF_INET6)):
            found = lookup(name, wanted)
            if found:
                break
        if found:
            resolved: list[tuple] = []
            for address in found:
                resolved += system(address, port, family, type, proto, flags & ~socket.AI_CANONNAME)
            if resolved:
                return resolved
        if error is not None:
            raise error
        return answers

    def restore() -> None:
        global _system_getaddrinfo
        socket.getaddrinfo = system
        _system_getaddrinfo = None

    _system_getaddrinfo = system
    socket.getaddrinfo = getaddrinfo
    if log is not None:
        log(f"Looking up addresses through {provider} (SEARCHIT_RESEARCH_DNS), not your provider's DNS")
    return restore
