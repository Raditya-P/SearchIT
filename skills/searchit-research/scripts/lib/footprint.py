"""Passive footprint of a company domain, read from public records only.

Reads the MX, SPF and DMARC records a domain publishes, through a public
DNS-over-HTTPS resolver, and the hostnames certificate-transparency logs list
under it, through crt.sh. The email verdict and the SPF lookup budget follow
sections 7 and 8 of ``skills/email-domain-security/SKILL.md``.

HARD BOUNDARY: this module contacts ``ALLOWED_HOSTS`` and nothing else. It
never opens a connection to a host of the domain it is asked about: no HTTP
request, no port check, no SMTP. ``fetch_json`` is the only function here that
touches the network, and it enforces the list on the first URL and on every
redirect. Anything that touches the target's own systems belongs to the recon
skills, which require authorization first.

Every string that comes back is untrusted: whoever runs a domain writes its
TXT records.
"""

from __future__ import annotations

import re
import time
import unicodedata
from collections.abc import Callable, Iterable
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlencode

from . import bounded_get, health, http, log
from .job_boards import detect

GOOGLE_DOH = "https://dns.google/resolve"
CLOUDFLARE_DOH = "https://cloudflare-dns.com/dns-query"
CRTSH = "https://crt.sh/"

# The only hosts this module may contact, on a first request or a redirect.
ALLOWED_HOSTS = frozenset({"dns.google", "cloudflare-dns.com", "crt.sh"})
_URL_POLICY = {
    "https_only": True,
    "allowed_ports": [443],
    "exact_hosts": sorted(ALLOWED_HOSTS),
}

TOTAL_SECONDS = 25.0
DNS_TIMEOUT = 5.0
# crt.sh fails fast (502, 404) or answers slowly, so the first try gets most of the time.
CT_TIMEOUT = 17.0
CT_ATTEMPTS = 2
CT_RETRY_DELAY = 1.0
MAX_WORKERS = 8

MAX_LOOKUPS = 10
MAX_VOID_LOOKUPS = 2
# Limits on this tool, not on SPF: a hostile chain must not run for ever.
MAX_SPF_HOSTS_QUERIED = 40
MAX_LOOKUPS_COUNTED = 100

MAX_HOSTNAMES_SHOWN = 25
MAX_RECORD_CHARS = 600
MAX_PARENT_QUERIES = 4

_TYPE_CODES = {"MX": 15, "TXT": 16}
_RCODES = {1: "FORMERR", 2: "SERVFAIL", 4: "NOTIMP", 5: "REFUSED"}

_HOSTNAME_RE = re.compile(
    r"(?=.{1,253}\Z)[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?"
    r"(?:\.[a-z0-9_](?:[a-z0-9_-]{0,61}[a-z0-9_])?)+"
)
_FQDN_RE = re.compile(
    r"(?=.{4,253}\Z)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"(?:[a-z]{2,63}|xn--[a-z0-9-]{1,59})"
)
# Names that never resolve on the public internet. Sending one to a public
# resolver would only disclose an internal name.
_RESERVED_TLDS = frozenset({
    "arpa", "corp", "example", "home", "internal", "intranet", "invalid", "lan", "local",
    "localdomain", "localhost", "onion", "private", "test",
})
# Public suffixes the engine's own heuristic takes for a company domain. A name
# directly under one belongs to someone else, so the suffix is neither a valid
# input nor a parent whose DMARC policy could apply.
_EXTRA_PUBLIC_SUFFIXES = frozenset({
    "biz.id", "desa.id", "go.id", "kop.id", "my.id", "ponpes.id", "sch.id", "web.id",
    "go.jp", "go.kr", "go.th",
})
# Letters the standard library's IDNA 2003 codec maps to different ones
# ("fass.de" for "faß.de"), which would look up another company's domain.
_IDNA_DEVIATIONS = frozenset("\u00df\u1e9e\u03c2\u200c\u200d")

_SPF_RE = re.compile(r"v=spf1(?:\s|\Z)", re.IGNORECASE)
_DMARC_RE = re.compile(r"v\s*=\s*DMARC1\s*(?:;|\Z)", re.IGNORECASE)
_TXT_CHUNK_RE = re.compile(r'"((?:[^"\\]|\\.)*)"', re.DOTALL)
_TXT_ESCAPE_RE = re.compile(r"\\(\d{3}|.)", re.DOTALL)
_DMARC_POLICIES = frozenset({"none", "quarantine", "reject"})

# Host suffix -> provider. Only suffixes that belong to one provider.
_MX_PROVIDERS = (
    ("google.com", "Google Workspace"),
    ("googlemail.com", "Google Workspace"),
    ("mail.protection.outlook.com", "Microsoft 365"),
    ("mx.microsoft", "Microsoft 365"),
    ("pphosted.com", "Proofpoint"),
    ("ppe-hosted.com", "Proofpoint"),
    ("mimecast.com", "Mimecast"),
    ("mimecast.co.za", "Mimecast"),
    ("barracudanetworks.com", "Barracuda"),
    ("iphmx.com", "Cisco Secure Email"),
    ("messagelabs.com", "Symantec Email Security.cloud"),
    ("zoho.com", "Zoho Mail"),
    ("zoho.eu", "Zoho Mail"),
    ("zoho.in", "Zoho Mail"),
    ("yandex.net", "Yandex 360"),
    ("messagingengine.com", "Fastmail"),
    ("protonmail.ch", "Proton Mail"),
    ("mx.cloudflare.net", "Cloudflare Email Routing"),
)
_SPF_SERVICES = (
    ("_spf.google.com", "Google Workspace"),
    ("_netblocks.google.com", "Google Workspace"),
    ("_netblocks2.google.com", "Google Workspace"),
    ("_netblocks3.google.com", "Google Workspace"),
    ("spf.protection.outlook.com", "Microsoft 365"),
    ("pphosted.com", "Proofpoint"),
    ("ppe-hosted.com", "Proofpoint"),
    ("mimecast.com", "Mimecast"),
    ("amazonses.com", "Amazon SES"),
    ("sendgrid.net", "Twilio SendGrid"),
    ("mailgun.org", "Mailgun"),
    ("spf.mtasv.net", "Postmark"),
    ("sparkpostmail.com", "SparkPost"),
    ("spf.mandrillapp.com", "Mailchimp Transactional (Mandrill)"),
    ("servers.mcsv.net", "Mailchimp"),
    ("_spf.salesforce.com", "Salesforce"),
    ("mktomail.com", "Marketo"),
    ("hubspotemail.net", "HubSpot"),
    ("mail.zendesk.com", "Zendesk"),
    ("_spf.atlassian.net", "Atlassian Cloud"),
    ("_spf.workday.com", "Workday"),
    ("_spf.intuit.com", "Intuit"),
    ("zoho.com", "Zoho Mail"),
    ("spf.messagingengine.com", "Fastmail"),
    ("_spf.protonmail.ch", "Proton Mail"),
)


class InvalidDomain(ValueError):
    """The input is not a public company domain."""


class ForbiddenHost(ValueError):
    """A URL outside ``ALLOWED_HOSTS`` reached the fetch function."""


class FetchError(Exception):
    """A public record source gave no usable answer. The message is ours."""


Fetcher = Callable[..., Any]


# --- Input -----------------------------------------------------------------


def _is_public_suffix(host: str) -> bool:
    return host in _EXTRA_PUBLIC_SUFFIXES or not detect.registrable_domain(host)


def normalize_domain(raw: str) -> str:
    """The domain as a lower-case ASCII FQDN, or ``InvalidDomain``."""
    if not isinstance(raw, str) or not raw or len(raw) > 1000:
        raise InvalidDomain("give one domain, such as example.com")
    if any(ch in _IDNA_DEVIATIONS for ch in raw):
        raise InvalidDomain("give this name in its xn-- form; its letters map to more than one domain")
    text = raw
    if not text.isascii():
        try:
            text = text.encode("idna").decode("ascii")
        except UnicodeError:
            raise InvalidDomain("not a valid internationalized domain name") from None
    host = text.lower().removesuffix(".")
    # Checked after encoding: IDNA maps full-width digits and slashes to ASCII.
    if not _FQDN_RE.fullmatch(host):
        raise InvalidDomain("not a fully qualified domain name (no IP address, URL, path, port or special characters)")
    if host.rsplit(".", 1)[-1] in _RESERVED_TLDS:
        raise InvalidDomain("a reserved or internal name is not a public domain")
    if _is_public_suffix(host):
        raise InvalidDomain("a public suffix is not a company domain")
    return host


# --- Untrusted text --------------------------------------------------------


def clean_text(value: Any, limit: int = MAX_RECORD_CHARS) -> str:
    """One printable line: no control, format or line-separator characters."""
    text = "".join(
        " " if unicodedata.category(ch) in ("Cc", "Zl", "Zp") else ch
        for ch in str(value)
        if unicodedata.category(ch) not in ("Cf", "Cs", "Co", "Cn")
    )
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit].rstrip() + " [cut]"


def inline_code(value: Any, limit: int = MAX_RECORD_CHARS) -> str:
    """An untrusted string as a Markdown code span it cannot close or escape."""
    text = clean_text(value, limit).replace("`", "'")
    return "`" + (text.replace("<", "&lt;").replace(">", "&gt;") or "(empty)") + "`"


# --- Transport -------------------------------------------------------------


def _allowed(url: str) -> bool:
    return bounded_get._url_matches_policy(url, _URL_POLICY)


def fetch_json(url: str, *, timeout: float, deadline: float) -> Any:
    """GET ``url`` as JSON. The only network call in this module.

    The URL and every redirect must be HTTPS on ``ALLOWED_HOSTS``. The engine
    transport stops waiting at the deadline even inside name resolution or a
    slow body, so ``timeout`` is a hard limit.
    """
    if not _allowed(url):
        raise ForbiddenHost("refused: not one of the public record hosts")
    now = time.monotonic()
    if deadline <= now:
        raise FetchError("time ran out")
    try:
        return http.request(
            # Cloudflare answers 400 unless Accept names exactly this type.
            "GET", url, headers={"Accept": "application/dns-json"},
            timeout=timeout, retries=1, retry_dns=False,
            deadline_monotonic=min(deadline, now + timeout), redirect_guard=_allowed,
        )
    except http.HTTPError as exc:
        if exc.status_code:
            reason = f"HTTP {exc.status_code}"
        elif isinstance(exc, http.ResponseTooLarge):
            reason = "the response was too large"
        else:
            reason = {
                health.TIMEOUT: "timed out", health.SCHEMA_DRIFT: "the response was not JSON",
            }.get(exc.outcome_state, "connection failed")
        raise FetchError(reason) from None
    except (ValueError, RecursionError):
        raise FetchError("the response was not JSON") from None


# --- DNS -------------------------------------------------------------------


@dataclass(frozen=True)
class DnsAnswer:
    """``status`` is ok, nodata (the name exists, no such record), nxdomain,
    or unavailable (inconclusive: never read as "no record")."""

    status: str
    records: tuple[str, ...] = ()
    detail: str = ""


def decode_txt(data: str) -> str:
    """Join the quoted chunks of one TXT record (Cloudflare's form). Google
    returns the joined text without quotes, which passes through."""
    if not data.startswith('"') or _TXT_CHUNK_RE.sub("", data).strip():
        return data

    def unescape(match: re.Match[str]) -> str:
        code = match.group(1)
        return code if len(code) == 1 else (chr(int(code)) if int(code) < 256 else "")

    return "".join(_TXT_ESCAPE_RE.sub(unescape, chunk) for chunk in _TXT_CHUNK_RE.findall(data))


class Resolver:
    """Public DNS-over-HTTPS lookups, cached for one run."""

    def __init__(self, fetch: Fetcher, deadline: float, pool: ThreadPoolExecutor) -> None:
        self._fetch = fetch
        self._deadline = deadline
        self._pool = pool
        self._endpoints = (GOOGLE_DOH, CLOUDFLARE_DOH)
        self._futures: dict[tuple[str, str], Future[DnsAnswer]] = {}

    def start(self, name: str, rtype: str) -> Future[DnsAnswer]:
        """Begin a lookup. Call from the main thread only."""
        key = (name, rtype)
        if key not in self._futures:
            self._futures[key] = self._pool.submit(self._resolve, name, rtype)
        return self._futures[key]

    def query(self, name: str, rtype: str) -> DnsAnswer:
        return self.start(name, rtype).result()

    def _resolve(self, name: str, rtype: str) -> DnsAnswer:
        reasons = []
        for endpoint in self._endpoints:
            url = f"{endpoint}?{urlencode({'name': name, 'type': rtype})}"
            try:
                payload = self._fetch(url, timeout=DNS_TIMEOUT, deadline=self._deadline)
            except FetchError as exc:
                reasons.append(str(exc))
                if endpoint == self._endpoints[0]:
                    # Do not wait on an unreachable resolver again this run.
                    self._endpoints = (*self._endpoints[1:], endpoint)
                continue
            answer = _read_answer(payload, rtype)
            if answer.status != "unavailable":
                return answer
            reasons.append(answer.detail)
        detail = " / ".join(dict.fromkeys(reasons)) or "no resolver answered"
        log.source_log("Footprint", f"{rtype} {name}: {detail}", tty_only=False)
        return DnsAnswer("unavailable", detail=detail)


def _read_answer(payload: Any, rtype: str) -> DnsAnswer:
    status = payload.get("Status") if isinstance(payload, dict) else None
    if not isinstance(status, int) or isinstance(status, bool):
        return DnsAnswer("unavailable", detail="unexpected resolver response")
    if status == 3:
        return DnsAnswer("nxdomain")
    if status != 0:
        return DnsAnswer("unavailable", detail=_RCODES.get(status, f"DNS status {status}"))
    rows = payload.get("Answer") or []
    if not isinstance(rows, list):
        return DnsAnswer("unavailable", detail="unexpected resolver response")
    # A CNAME on the way to the answer is listed too; keep the asked type only.
    data = [
        row["data"] for row in rows
        if isinstance(row, dict) and row.get("type") == _TYPE_CODES[rtype] and isinstance(row.get("data"), str)
    ]
    if rtype == "TXT":
        data = [decode_txt(item) for item in data]
    return DnsAnswer("ok", tuple(data)) if data else DnsAnswer("nodata")


# --- SPF -------------------------------------------------------------------


@dataclass(frozen=True)
class SpfRecord:
    """One SPF record. ``costs`` lists the terms that cost a DNS lookup, as
    ``(kind, target)``; a target is kept for include and redirect only."""

    text: str
    costs: tuple[tuple[str, str], ...]
    all_qualifier: str | None

    @property
    def redirect(self) -> str | None:
        return next((target for kind, target in self.costs if kind == "redirect"), None)


def spf_records(answer: DnsAnswer) -> list[str]:
    return [text for text in answer.records if _SPF_RE.match(text)]


def parse_spf(text: str) -> SpfRecord:
    costs: list[tuple[str, str]] = []
    redirect: str | None = None
    all_qualifier: str | None = None
    for token in text.split()[1:]:
        qualifier = token[0] if token[0] in "+-~?" else "+"
        term = token[1:] if token[0] in "+-~?" else token
        low = term.lower()
        if low == "all":
            # RFC 7208 5.1: later mechanisms and any redirect= are never reached.
            all_qualifier = qualifier
            break
        if low.startswith("include:"):
            costs.append(("include", low[8:].removesuffix(".")))
        elif low.startswith("redirect="):
            redirect = redirect or low[9:].removesuffix(".")
        elif low.startswith("exists:"):
            costs.append(("exists", ""))
        else:
            name = re.split(r"[:/]", low, maxsplit=1)[0]
            if name in ("a", "mx", "ptr"):
                costs.append((name, ""))
    if redirect and all_qualifier is None:
        costs.append(("redirect", redirect))
    return SpfRecord(text, tuple(costs), all_qualifier)


@dataclass
class SpfBudget:
    """The RFC 7208 4.6.4 count over the whole include/redirect chain."""

    lookups: int = 0
    void: int = 0
    dead: list[str] = field(default_factory=list)
    no_spf: list[str] = field(default_factory=list)
    unresolved: list[str] = field(default_factory=list)
    macros: list[str] = field(default_factory=list)
    open_includes: list[str] = field(default_factory=list)
    uses_ptr: bool = False
    stopped: bool = False

    @property
    def complete(self) -> bool:
        return not (self.unresolved or self.stopped)

    @property
    def perm_error(self) -> bool:
        return self.lookups > MAX_LOOKUPS or self.void > MAX_VOID_LOOKUPS


def _walkable(target: str) -> bool:
    return "%" not in target and bool(_HOSTNAME_RE.fullmatch(target))


def fetch_spf_chain(resolver: Resolver, domain: str, root: SpfRecord) -> dict[str, DnsAnswer]:
    """Every include/redirect target reachable from ``root``, level by level."""
    answers: dict[str, DnsAnswer] = {}
    level = [root]
    while level:
        wanted = dict.fromkeys(
            target for record in level for kind, target in record.costs
            if kind in ("include", "redirect") and _walkable(target) and target != domain and target not in answers
        )
        hosts = list(wanted)[: MAX_SPF_HOSTS_QUERIED - len(answers)]
        for host in hosts:
            resolver.start(host, "TXT")
        level = []
        for host in hosts:
            answers[host] = resolver.query(host, "TXT")
            level.extend(parse_spf(text) for text in spf_records(answers[host])[:1])
    return answers


def measure_spf(domain: str, root: SpfRecord, answers: dict[str, DnsAnswer]) -> SpfBudget:
    """Count lookups the way a receiver does: a target reached twice costs twice."""
    budget = SpfBudget()

    def note(names: list[str], name: str) -> None:
        if name not in names:
            names.append(name)

    def visit(record: SpfRecord, path: tuple[str, ...]) -> None:
        for kind, target in record.costs:
            if budget.lookups >= MAX_LOOKUPS_COUNTED:
                budget.stopped = True
                return
            budget.lookups += 1
            budget.uses_ptr = budget.uses_ptr or kind == "ptr"
            if kind not in ("include", "redirect") or target in path:
                continue
            if "%" in target:
                note(budget.macros, target)
                continue
            answer = answers.get(target)
            if answer is None or answer.status == "unavailable":
                note(budget.unresolved, target)
                continue
            texts = spf_records(answer)
            if not texts:
                budget.void += 1
                note(budget.dead if answer.status == "nxdomain" else budget.no_spf, target)
                continue
            child = parse_spf(texts[0])
            if kind == "include" and child.all_qualifier == "+":
                note(budget.open_includes, target)
            visit(child, (*path, target))

    visit(root, (domain,))
    return budget


@dataclass(frozen=True)
class SpfView:
    """What the verdict needs from SPF. ``status`` is present, none, multiple
    or unavailable. ``all_known`` is False when the record hands its last word
    to a redirect target that could not be read."""

    status: str
    record: SpfRecord | None = None
    count: int = 0
    all_qualifier: str | None = None
    all_known: bool = True
    detail: str = ""


def view_spf(domain: str, answer: DnsAnswer, resolver: Resolver) -> tuple[SpfView, SpfBudget | None]:
    if answer.status == "unavailable":
        return SpfView("unavailable", detail=answer.detail), None
    texts = spf_records(answer)
    if not texts:
        return SpfView("none"), None
    if len(texts) > 1:
        return SpfView("multiple", record=parse_spf(texts[0]), count=len(texts)), None
    root = parse_spf(texts[0])
    answers = fetch_spf_chain(resolver, domain, root)
    qualifier, known = root.all_qualifier, True
    record, seen = root, {domain}
    while record.redirect:
        target = record.redirect
        reached = answers.get(target)
        if target in seen:
            break
        if reached is None or reached.status == "unavailable":
            known = False
            break
        following = spf_records(reached)
        if not following:
            break
        seen.add(target)
        record = parse_spf(following[0])
        qualifier = record.all_qualifier
    view = SpfView("present", record=root, count=1, all_qualifier=qualifier, all_known=known)
    return view, measure_spf(domain, root, answers)


# --- DMARC -----------------------------------------------------------------


@dataclass(frozen=True)
class DmarcView:
    """``status`` is present, duplicate, none or unavailable. ``inherited`` is
    set when the record belongs to a parent domain and may apply here."""

    status: str
    name: str
    texts: tuple[str, ...] = ()
    inherited: bool = False
    detail: str = ""


def parse_dmarc(text: str) -> dict[str, str]:
    tags: dict[str, str] = {}
    for part in text.split(";"):
        name, separator, value = part.partition("=")
        if separator:
            tags.setdefault(name.strip().lower(), value.strip().lower())
    return tags


def _view_dmarc_at(name: str, answer: DnsAnswer, *, inherited: bool = False) -> DmarcView:
    if answer.status == "unavailable":
        return DmarcView("unavailable", name, inherited=inherited, detail=answer.detail)
    texts = tuple(text for text in answer.records if _DMARC_RE.match(text))
    status = "none" if not texts else "present" if len(texts) == 1 else "duplicate"
    return DmarcView(status, name, texts, inherited)


def view_dmarc(domain: str, resolver: Resolver) -> DmarcView:
    """The record at ``_dmarc.<domain>``, else the nearest parent's."""
    own = _view_dmarc_at(f"_dmarc.{domain}", resolver.query(f"_dmarc.{domain}", "TXT"))
    if own.status != "none":
        return own
    labels = domain.split(".")
    parents = [".".join(labels[index:]) for index in range(1, len(labels) - 1)]
    names = [f"_dmarc.{parent}" for parent in parents if not _is_public_suffix(parent)][:MAX_PARENT_QUERIES]
    for name in names:
        resolver.start(name, "TXT")
    views = [_view_dmarc_at(name, resolver.query(name, "TXT"), inherited=True) for name in names]
    return next((view for view in views if view.status != "none"), own)


# --- Verdict ---------------------------------------------------------------


@dataclass(frozen=True)
class Verdict:
    """The composite verdict of email-domain-security section 7. ``rule`` is
    its priority number there, None when nothing is spoofable or known."""

    label: str
    severity: str | None
    confidence: str
    vector: str | None
    reasons: tuple[str, ...]
    rule: int | None = None
    subdomain_policy: str | None = None


def assess(spf: SpfView, dmarc: DmarcView) -> Verdict:
    """First matching rule wins. Severity stops at HIGH, confidence at FIRM."""
    reasons: list[str] = []
    if spf.status == "none":
        reasons.append("No SPF record is published: the envelope return-path is unauthenticated.")
    elif spf.status == "multiple":
        reasons.append(
            f"{spf.count} SPF records are published and receivers use none of them (PermError): "
            "the envelope return-path is unauthenticated."
        )
    elif spf.status == "present" and spf.all_known and spf.all_qualifier in ("+", None):
        ending = "ends in `+all`" if spf.all_qualifier else "has no terminal `all`"
        reasons.append(f"The SPF record {ending}: the envelope accepts any sender.")
    spf_open = spf.status == "present" and spf.all_known and spf.all_qualifier == "+"
    spf_unknown = spf.status == "unavailable" or not spf.all_known

    def spoofable(rule: int, severity: str, vector: str, *why: str, sub: str | None = None) -> Verdict:
        confidence = "FIRM"
        if spf_unknown and severity != "HIGH":
            confidence = "TENTATIVE"
            why += ("SPF could not be read in full. If it ends in `+all`, the severity is HIGH.",)
        if dmarc.inherited and rule != 2:
            confidence = "TENTATIVE"
        return Verdict(
            "SPOOFABLE", severity, confidence, f"header-From spoof ({vector})", (*reasons, *why), rule, sub,
        )

    if dmarc.inherited and dmarc.status in ("present", "duplicate"):
        own = dmarc.name.removeprefix("_dmarc.")
        reasons.append(
            f"This host has no DMARC record of its own. The policy of its parent {own} may apply to it."
        )
    if dmarc.status == "duplicate":
        return spoofable(
            1, "HIGH", "exact domain, duplicate DMARC ignored",
            f"{len(dmarc.texts)} DMARC records are published at one name. Receivers must ignore the whole set, "
            "so no policy is enforced.",
        )
    if spf_open:
        return spoofable(
            2, "HIGH", "exact domain, SPF +all bypasses DMARC",
            "Any sending IP passes SPF for this domain, so DMARC passes on the SPF leg and a spoofed message is "
            "delivered even under p=reject.",
        )
    if dmarc.status == "unavailable":
        return Verdict(
            "INCONCLUSIVE", None, "TENTATIVE", None,
            (*reasons, "DMARC could not be read, which is not the same as having no DMARC record."),
        )
    if dmarc.status == "none":
        return spoofable(
            3, "HIGH", "exact domain",
            "No DMARC record is published, so nothing tells receivers to check the visible From: address. "
            "SPF alone does not cover it.",
        )

    tags = parse_dmarc(dmarc.texts[0])
    policy = tags.get("p", "")
    explicit_sub = tags.get("sp")
    subdomain = explicit_sub if explicit_sub is not None else policy
    if dmarc.inherited and policy in _DMARC_POLICIES:
        policy = subdomain
    # Reasons are printed as they are, so a value of the record's own never enters one.
    shown_sub = subdomain if subdomain in _DMARC_POLICIES else "invalid" if explicit_sub is not None else None
    if policy not in ("quarantine", "reject"):
        why = "DMARC is p=none: receivers report spoofed mail and still deliver it." if policy == "none" else (
            "The DMARC policy is missing or malformed, so receivers have no policy to enforce."
        )
        return spoofable(4, "HIGH", "exact domain", why, sub=shown_sub)
    if policy == "quarantine":
        return spoofable(
            5, "MEDIUM", "exact domain, quarantined",
            "DMARC is p=quarantine: spoofed mail is sent to spam, where it can still be opened.", sub=shown_sub,
        )
    percent = _percent(tags.get("pct"))
    if percent < 100:
        return spoofable(
            6, "MEDIUM", f"pct={percent}, ~{100 - percent}% not rejected",
            f"DMARC is p=reject for {percent}% of mail only.", sub=shown_sub,
        )
    if subdomain not in ("quarantine", "reject"):
        return spoofable(
            7, "MEDIUM", "subdomain",
            f"DMARC rejects spoofs of the domain itself, but its subdomain policy (sp={shown_sub}) leaves subdomains open.",
            sub=shown_sub,
        )
    if spf_unknown:
        return Verdict(
            "INCONCLUSIVE", None, "TENTATIVE", None,
            (*reasons, "DMARC enforces p=reject, but SPF could not be read in full and an `+all` there would bypass it."),
            subdomain_policy=shown_sub,
        )
    reasons.append("DMARC is p=reject for all mail and covers subdomains.")
    if subdomain == "quarantine":
        reasons.append("Spoofed subdomain mail is quarantined (sp=quarantine), not rejected.")
    return Verdict(
        "NOT SPOOFABLE", "INFO", "TENTATIVE" if dmarc.inherited else "FIRM",
        "not spoofable (DMARC reject enforced)", tuple(reasons), subdomain_policy=shown_sub,
    )


def _percent(raw: str | None) -> int:
    """pct=, or its default of 100 when absent or invalid (RFC 7489 6.3)."""
    return int(raw) if raw and re.fullmatch(r"[0-9]{1,3}", raw) and int(raw) <= 100 else 100


# --- MX and services -------------------------------------------------------


@dataclass(frozen=True)
class MxView:
    """``status`` is ok, null (RFC 7505: accepts no mail), none or unavailable."""

    status: str
    hosts: tuple[str, ...] = ()
    detail: str = ""


def view_mx(answer: DnsAnswer) -> MxView:
    if answer.status == "unavailable":
        return MxView("unavailable", detail=answer.detail)
    rows = []
    for record in answer.records:
        preference, _, host = record.strip().partition(" ")
        rows.append((int(preference) if re.fullmatch(r"[0-9]{1,5}", preference) else 65536, host.strip().lower()))
    rows.sort()
    if len(rows) == 1 and rows[0][1] == ".":
        return MxView("null")
    hosts = tuple(dict.fromkeys(clean_text(host.removesuffix("."), 253) for _, host in rows if host.strip(".")))
    return MxView("ok", hosts) if hosts else MxView("none")


def _matches(host: str, table: tuple[tuple[str, str], ...]) -> str | None:
    return next((name for suffix, name in table if host == suffix or host.endswith("." + suffix)), None)


def _names(hosts: Iterable[str], table: tuple[tuple[str, str], ...]) -> list[str]:
    return list(dict.fromkeys(name for host in hosts if (name := _matches(host, table))))


# --- Certificate transparency ----------------------------------------------


@dataclass(frozen=True)
class CtView:
    """``status`` is ok or unavailable. ``hostnames`` holds the ones shown."""

    status: str
    hostnames: tuple[str, ...] = ()
    total: int = 0
    wildcards: int = 0
    detail: str = ""


def read_ct_rows(domain: str, rows: Any) -> CtView:
    if not isinstance(rows, list):
        raise FetchError("unexpected response")
    newest: dict[str, str] = {}
    wildcards: set[str] = set()
    readable = False
    for row in rows:
        if not isinstance(row, dict):
            continue
        issued = row.get("not_before") if isinstance(row.get("not_before"), str) else ""
        for key in ("name_value", "common_name"):
            value = row.get(key)
            if not isinstance(value, str):
                continue
            readable = True
            for name in value.lower().split("\n"):
                name = name.strip().removesuffix(".")
                if not name.endswith("." + domain):
                    continue
                if name.startswith("*."):
                    wildcards.add(name)
                elif _HOSTNAME_RE.fullmatch(name):
                    newest[name] = max(newest.get(name, ""), issued)
    if rows and not readable:
        raise FetchError("unexpected response")
    ordered = sorted(sorted(newest), key=lambda name: newest[name], reverse=True)
    return CtView("ok", tuple(ordered[:MAX_HOSTNAMES_SHOWN]), len(ordered), len(wildcards))


def fetch_ct(
    domain: str, fetch: Fetcher, deadline: float, sleep: Callable[[float], None] = time.sleep,
) -> CtView:
    url = f"{CRTSH}?{urlencode({'q': '%.' + domain, 'output': 'json'})}"
    reasons = []
    for attempt in range(CT_ATTEMPTS):
        if attempt:
            sleep(max(0.0, min(CT_RETRY_DELAY, deadline - time.monotonic())))
        try:
            return read_ct_rows(domain, fetch(url, timeout=CT_TIMEOUT, deadline=deadline))
        except FetchError as exc:
            reasons.append(str(exc))
            log.source_log("Footprint", f"crt.sh attempt {attempt + 1}: {exc}", tty_only=False)
    return CtView("unavailable", detail=" / ".join(dict.fromkeys(reasons)))


# --- Report ----------------------------------------------------------------


@dataclass(frozen=True)
class Footprint:
    domain: str
    checked_at: str
    # True, False (NXDOMAIN) or None (could not be read).
    exists: bool | None
    spf: SpfView
    budget: SpfBudget | None
    dmarc: DmarcView
    mx: MxView
    verdict: Verdict | None
    ct: CtView

    @property
    def mail_providers(self) -> list[str]:
        return _names(self.mx.hosts, _MX_PROVIDERS)

    @property
    def spf_services(self) -> list[str]:
        """Senders the domain's own record names; a vendor's vendors do not count."""
        costs = self.spf.record.costs if self.spf.record else ()
        return _names((target for kind, target in costs if kind in ("include", "redirect")), _SPF_SERVICES)

    @property
    def unavailable(self) -> list[tuple[str, str]]:
        """What this run could not read, with the reason."""
        parts = [
            (name, view.detail or "no answer")
            for name, view in (("SPF", self.spf), ("DMARC", self.dmarc), ("MX", self.mx),
                               ("Certificate transparency (crt.sh)", self.ct))
            if view.status == "unavailable"
        ]
        if self.budget and self.budget.unresolved:
            parts.append(("SPF include chain", f"{len(self.budget.unresolved)} target(s) gave no answer"))
        return parts


def collect(domain: str, *, fetch: Fetcher = fetch_json) -> Footprint:
    """Read every public record for an already normalized ``domain``."""
    deadline = time.monotonic() + TOTAL_SECONDS
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        resolver = Resolver(fetch, deadline, pool)
        certificates = pool.submit(fetch_ct, domain, fetch, deadline)
        resolver.start(domain, "TXT")
        resolver.start(domain, "MX")
        resolver.start(f"_dmarc.{domain}", "TXT")
        apex = resolver.query(domain, "TXT")
        exists = None if apex.status == "unavailable" else apex.status != "nxdomain"
        spf, budget = view_spf(domain, apex, resolver)
        dmarc = view_dmarc(domain, resolver)
        mx = view_mx(resolver.query(domain, "MX"))
        ct = certificates.result()
    return Footprint(
        domain=domain,
        checked_at=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        exists=exists, spf=spf, budget=budget, dmarc=dmarc, mx=mx,
        # A name that is not in DNS has no published policy to judge.
        verdict=None if exists is False else assess(spf, dmarc),
        ct=ct,
    )


def spf_findings(budget: SpfBudget | None) -> list[dict[str, str]]:
    """Supply-chain issues with the base severities of section 8.5."""
    if budget is None:
        return []
    found = []
    if budget.lookups > MAX_LOOKUPS:
        found.append({"issue": "lookup-overflow", "severity": "MEDIUM"})
    if budget.void > MAX_VOID_LOOKUPS:
        found.append({"issue": "void-lookup-overflow", "severity": "MEDIUM"})
    found += [{"issue": "dead-include-lead", "severity": "MEDIUM", "host": host} for host in budget.dead]
    if budget.uses_ptr:
        found.append({"issue": "deprecated-ptr", "severity": "LOW"})
    return found


def to_dict(result: Footprint) -> dict[str, Any]:
    def cleaned(items: Iterable[str]) -> list[str]:
        return [clean_text(item) for item in items]

    spf, budget, dmarc, mx, ct, verdict = (
        result.spf, result.budget, result.dmarc, result.mx, result.ct, result.verdict,
    )
    return {
        "schema": "searchit-research-footprint/1",
        "domain": result.domain,
        "checked_at": result.checked_at,
        "contacted_hosts_allowed": sorted(ALLOWED_HOSTS),
        "domain_exists": result.exists,
        "email": {
            "verdict": verdict and {
                "label": verdict.label, "rule": verdict.rule, "severity": verdict.severity,
                "confidence": verdict.confidence, "vector": verdict.vector, "reasons": list(verdict.reasons),
                "effective_subdomain_policy": verdict.subdomain_policy,
            },
            "spf": {"status": spf.status, "record": clean_text(spf.record.text) if spf.record else None},
            "spf_lookups": budget and {
                "lookups": budget.lookups, "lookup_limit": MAX_LOOKUPS,
                "void": budget.void, "void_limit": MAX_VOID_LOOKUPS,
                "complete": budget.complete, "over_limit": budget.perm_error,
                "dead_include_leads": cleaned(budget.dead), "targets_without_spf": cleaned(budget.no_spf),
                "not_judged_no_answer": cleaned(budget.unresolved),
                "not_resolved_macro": cleaned(budget.macros),
                "includes_ending_in_plus_all": cleaned(budget.open_includes),
            },
            "spf_findings": [{key: clean_text(value) for key, value in item.items()} for item in spf_findings(budget)],
            "dmarc": {
                "status": dmarc.status, "name": dmarc.name, "from_parent_domain": dmarc.inherited,
                "records": cleaned(dmarc.texts),
            },
            "mx": {"status": mx.status, "hosts": list(mx.hosts)},
            "mail_providers": result.mail_providers,
            "spf_services": result.spf_services,
        },
        "certificate_transparency": {
            "status": ct.status, "hostnames_total": ct.total if ct.status == "ok" else None,
            "hostnames": list(ct.hostnames), "wildcard_names": ct.wildcards if ct.status == "ok" else None,
        },
        "unavailable": [{"part": part, "reason": reason} for part, reason in result.unavailable],
    }


def render_markdown(result: Footprint) -> str:
    lines = [
        "## Passive Footprint",
        "",
        f"Domain: {inline_code(result.domain)} | checked {result.checked_at} | public records only: "
        "DNS through a public resolver, certificate logs through crt.sh. "
        "No connection was made to the domain's own systems.",
        "",
        "**Email security, as published in DNS today**",
        *_email_lines(result),
        "",
        "**Hostnames in certificate-transparency logs**",
        *_ct_lines(result),
    ]
    if result.unavailable:
        lines += ["", "**Unavailable in this run (not the same as none found)**"]
        lines += [f"- {part}: {reason}" for part, reason in result.unavailable]
    return "\n".join(lines) + "\n"


def _email_lines(result: Footprint) -> list[str]:
    if result.exists is False:
        return ["- The domain does not exist in public DNS (NXDOMAIN). Check the spelling. No verdict."]
    lines = []
    verdict = result.verdict
    if verdict:
        severity = f" | severity {verdict.severity}" if verdict.severity else ""
        rule = f" | rule {verdict.rule}" if verdict.rule else ""
        lines.append(f"- Verdict: {verdict.label}{severity} | confidence {verdict.confidence}{rule}")
        if verdict.vector:
            lines.append(f"- Vector: {verdict.vector}")
        lines += [f"- Why: {reason}" for reason in verdict.reasons]
    spf, dmarc, mx, budget = result.spf, result.dmarc, result.mx, result.budget
    lines.append("- SPF: " + {
        "none": "no record published",
        "unavailable": "unavailable",
        "multiple": f"{spf.count} records published, the first is ",
    }.get(spf.status, "") + (inline_code(spf.record.text) if spf.record else ""))
    if budget:
        lines += _budget_lines(budget)
    where = f"at {inline_code(dmarc.name)}" + (" (parent domain)" if dmarc.inherited else "")
    if dmarc.texts:
        lines += [f"- DMARC {where}: {inline_code(text)}" for text in dmarc.texts[:5]]
    else:
        lines.append(f"- DMARC {where}: " + ("unavailable" if dmarc.status == "unavailable" else "no record published"))
    lines.append("- MX: " + {
        "none": "no record published",
        "null": "null MX (the domain states that it accepts no mail)",
        "unavailable": "unavailable",
    }.get(mx.status, ", ".join(inline_code(host, 253) for host in mx.hosts[:10])))
    if result.mail_providers:
        lines.append(f"- Mail provider, from MX: {', '.join(result.mail_providers)}")
    if result.spf_services:
        lines.append(f"- Services the SPF record authorizes to send: {', '.join(result.spf_services)}")
    return lines


def _budget_lines(budget: SpfBudget) -> list[str]:
    def listed(names: list[str]) -> str:
        shown = ", ".join(inline_code(name, 253) for name in names[:10])
        return shown + (f" and {len(names) - 10} more" if len(names) > 10 else "")

    at_least = "" if budget.complete else "at least "
    line = (
        f"- SPF lookups: {at_least}{budget.lookups} (limit {MAX_LOOKUPS}), "
        f"void lookups: {at_least}{budget.void} (limit {MAX_VOID_LOOKUPS})"
    )
    if budget.perm_error:
        line += ". Over the limit: a receiver that reaches it returns PermError and treats SPF as absent. Severity MEDIUM"
    lines = [line]
    if budget.dead:
        lines.append(
            f"- SPF targets that do not exist (NXDOMAIN): {listed(budget.dead)}. A lead only, severity MEDIUM: "
            "whether the name can be registered was not checked"
        )
    if budget.no_spf:
        lines.append(f"- SPF targets that exist but publish no SPF record: {listed(budget.no_spf)}")
    if budget.unresolved:
        lines.append(f"- SPF targets not judged, because the lookup gave no answer: {listed(budget.unresolved)}")
    if budget.macros:
        lines.append(f"- SPF targets with a macro, counted and not resolved: {listed(budget.macros)}")
    if budget.open_includes:
        lines.append(
            f"- Included records that end in +all, which pass any sender: {listed(budget.open_includes)}. "
            "The verdict above reads the domain's own record only"
        )
    if budget.uses_ptr:
        lines.append("- The SPF chain uses the deprecated `ptr` mechanism. Severity LOW")
    return lines


def _ct_lines(result: Footprint) -> list[str]:
    ct = result.ct
    if ct.status != "ok":
        return [f"- unavailable: crt.sh gave no usable answer ({ct.detail or 'no answer'}). This says nothing about how many there are."]
    wildcard = f" {ct.wildcards} wildcard name(s) are not listed; they do not say which hosts exist." if ct.wildcards else ""
    if not ct.total:
        return [f"- crt.sh answered and lists no hostname under this domain.{wildcard}"]
    shown = "" if ct.total <= len(ct.hostnames) else f", {len(ct.hostnames)} shown, most recently certified first"
    return [
        f"- {ct.total} distinct hostname(s) found{shown}. A logged name is not proof that the host is live today.{wildcard}",
        f"- {', '.join(inline_code(name, 253) for name in ct.hostnames)}",
    ]
