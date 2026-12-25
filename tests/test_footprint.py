"""Passive company footprint: verdict, SPF budget, sources and boundary.

No test here reaches the network: a fake fetcher answers for the resolver and
crt.sh, and the redirect tests run the engine's transport over a fake handler.
"""

import email.message
import importlib.util
import io
import itertools
import json
import re
import urllib.request
import urllib.response
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

import pytest

from lib import footprint, http

SCRIPT = Path(__file__).resolve().parents[1] / "skills" / "searchit-research" / "scripts" / "footprint.py"
DOMAIN = "acme.com"
REJECT = "v=DMARC1; p=reject"
SERVFAIL, NXDOMAIN = 2, 3


@pytest.fixture(autouse=True)
def no_retry_delay(monkeypatch):
    monkeypatch.setattr(footprint, "CT_RETRY_DELAY", 0)


class FakeSources:
    """Answers for the two resolvers and crt.sh.

    ``zone`` maps a name, or ``(name, "MX")``, to TXT/MX records, to a DNS
    status code, or to an exception. A name that is absent gives NOERROR with
    no answer. ``ct`` is a list of crt.sh replies, the last one repeating.
    """

    def __init__(self, zone=None, ct=None, google=None):
        self.zone = zone or {}
        self.ct = [[]] if ct is None else ct
        self.google = google
        self.urls = []

    def __call__(self, url, *, timeout, deadline):
        self.urls.append(url)
        parts = urlsplit(url)
        query = parse_qs(parts.query)
        if parts.hostname == "crt.sh":
            reply = self.ct[min(sum("crt.sh" in seen for seen in self.urls), len(self.ct)) - 1]
            if isinstance(reply, Exception):
                raise reply
            return reply
        if parts.hostname == "dns.google" and self.google is not None:
            if isinstance(self.google, Exception):
                raise self.google
            return self.google
        name, rtype = query["name"][0], query["type"][0]
        value = self.zone.get(name if rtype == "TXT" else (name, rtype), [])
        if isinstance(value, Exception):
            raise value
        if isinstance(value, int):
            return {"Status": value}
        code = {"TXT": 16, "MX": 15}[rtype]
        return {"Status": 0, "Answer": [{"name": f"{name}.", "type": code, "data": item} for item in value]}


def run(zone=None, domain=DOMAIN, **sources):
    return footprint.collect(domain, fetch=FakeSources(zone, **sources))


def verdict(spf=("v=spf1 -all",), dmarc=(REJECT,), **zone):
    return run({DOMAIN: spf, f"_dmarc.{DOMAIN}": dmarc, **zone}).verdict


def budget(spf, zone=None):
    return run({DOMAIN: [spf], **(zone or {})}).budget


# --- Composite verdict, email-domain-security section 7 ---------------------


@pytest.mark.parametrize(("spf", "dmarc", "rule", "severity", "vector"), [
    (["v=spf1 -all"], [REJECT, "v=DMARC1; p=none"], 1, "HIGH",
     "header-From spoof (exact domain, duplicate DMARC ignored)"),
    (["v=spf1 include:a.example.net +all"], ["v=DMARC1; p=reject; pct=100; sp=reject"], 2, "HIGH",
     "header-From spoof (exact domain, SPF +all bypasses DMARC)"),
    (["v=spf1 all"], [REJECT], 2, "HIGH", "header-From spoof (exact domain, SPF +all bypasses DMARC)"),
    (["v=spf1 -all"], [], 3, "HIGH", "header-From spoof (exact domain)"),
    (["v=spf1 -all"], ["v=DMARC1; p=none"], 4, "HIGH", "header-From spoof (exact domain)"),
    (["v=spf1 -all"], ["v=DMARC1; rua=mailto:x@acme.com"], 4, "HIGH", "header-From spoof (exact domain)"),
    (["v=spf1 -all"], ["v=DMARC1; p=rejct"], 4, "HIGH", "header-From spoof (exact domain)"),
    (["v=spf1 -all"], ["v=DMARC1; p=quarantine"], 5, "MEDIUM", "header-From spoof (exact domain, quarantined)"),
    (["v=spf1 -all"], ["v=DMARC1; p=quarantine; pct=10"], 5, "MEDIUM",
     "header-From spoof (exact domain, quarantined)"),
    (["v=spf1 -all"], ["v=DMARC1; p=reject; pct=25; sp=none"], 6, "MEDIUM",
     "header-From spoof (pct=25, ~75% not rejected)"),
    (["v=spf1 -all"], ["v=DMARC1; p=reject; sp=none"], 7, "MEDIUM", "header-From spoof (subdomain)"),
])
def test_each_rule_gives_its_severity_and_vector(spf, dmarc, rule, severity, vector):
    result = verdict(spf, dmarc)
    assert (result.label, result.rule, result.severity, result.vector) == ("SPOOFABLE", rule, severity, vector)
    assert result.confidence == "FIRM"


@pytest.mark.parametrize("record", [
    "v=DMARC1; p=reject",
    "v=DMARC1; p=reject; pct=100; sp=reject",
    "v=DMARC1;p=REJECT;",
    "v=DMARC1; p=reject; pct=lots",
    "v=DMARC1; p=reject; pct=900",
])
def test_full_enforcement_is_the_only_not_spoofable_result(record):
    result = verdict(dmarc=[record])
    assert (result.label, result.severity, result.rule) == ("NOT SPOOFABLE", "INFO", None)
    assert result.vector == "not spoofable (DMARC reject enforced)"


@pytest.mark.parametrize(("spf", "dmarc", "rule"), [
    (["v=spf1 +all"], [REJECT, REJECT + "; sp=none"], 1),
    (["v=spf1 +all"], [], 2),
    (["v=spf1 +all"], ["v=DMARC1; p=none"], 2),
])
def test_an_earlier_rule_wins(spf, dmarc, rule):
    assert verdict(spf, dmarc).rule == rule


def test_absent_sp_inherits_the_policy_and_explicit_sp_overrides_it():
    assert verdict(dmarc=["v=DMARC1; p=reject"]).subdomain_policy == "reject"
    assert verdict(dmarc=["v=DMARC1; p=reject"]).label == "NOT SPOOFABLE"
    assert verdict(dmarc=["v=DMARC1; p=reject; sp=none"]).rule == 7
    # sp= never rescues the domain itself.
    assert verdict(dmarc=["v=DMARC1; p=none; sp=reject"]).rule == 4
    # Section 7's table counts sp=quarantine as enforced; say that it is weaker.
    quarantined = verdict(dmarc=["v=DMARC1; p=reject; sp=quarantine"])
    assert quarantined.label == "NOT SPOOFABLE"
    assert any("sp=quarantine" in reason for reason in quarantined.reasons)


def test_context_reasons_come_first():
    assert "unauthenticated" in verdict(spf=()).reasons[0]
    assert "accepts any sender" in verdict(spf=["v=spf1 +all"]).reasons[0]
    assert "accepts any sender" in verdict(spf=["v=spf1 ip4:192.0.2.1"]).reasons[0]
    assert "accepts any sender" not in " ".join(verdict(spf=["v=spf1 ~all"]).reasons)


def test_several_spf_records_do_not_count_as_a_pass_for_everyone():
    result = verdict(spf=["v=spf1 +all", "v=spf1 -all"])
    assert result.rule is None
    assert "2 SPF records" in result.reasons[0]


def test_severity_and_confidence_never_pass_their_ceilings():
    spf_options = [(), ["v=spf1 +all"], ["v=spf1 -all"], ["v=spf1 a", "v=spf1 mx"], SERVFAIL, NXDOMAIN]
    dmarc_options = [
        (), [REJECT, REJECT], SERVFAIL, NXDOMAIN, ["v=DMARC1"],
        *([f"v=DMARC1; p={p}; sp={sp}; pct={pct}"]
          for p, sp, pct in itertools.product(["none", "quarantine", "reject", "x"], ["none", "reject"], ["5", "100"])),
    ]
    for spf, dmarc in itertools.product(spf_options, dmarc_options):
        result = verdict(spf, dmarc)
        if spf == NXDOMAIN:
            assert result is None
            continue
        assert result.severity in ("HIGH", "MEDIUM", "INFO", None)
        assert result.confidence in ("FIRM", "TENTATIVE")
        assert (result.severity is None) == (result.label == "INCONCLUSIVE")


# --- What could not be read is never judged ---------------------------------


def test_unread_dmarc_is_inconclusive_and_not_missing():
    result = run({DOMAIN: ["v=spf1 -all"], f"_dmarc.{DOMAIN}": SERVFAIL})
    assert result.verdict.label == "INCONCLUSIVE"
    text = footprint.render_markdown(result)
    assert "- DMARC at `_dmarc.acme.com`: unavailable" in text
    assert "no record published" not in text.split("- DMARC", 1)[1].split("\n", 1)[0]
    assert "- DMARC: SERVFAIL" in text
    # SPF +all is spoofable whatever DMARC says.
    assert verdict(["v=spf1 +all"], SERVFAIL).rule == 2


def test_unread_spf_withholds_a_clean_verdict():
    assert verdict(spf=SERVFAIL).label == "INCONCLUSIVE"
    weaker = verdict(spf=SERVFAIL, dmarc=["v=DMARC1; p=quarantine"])
    assert (weaker.rule, weaker.severity, weaker.confidence) == (5, "MEDIUM", "TENTATIVE")
    # Nothing SPF could say makes a HIGH verdict worse.
    assert verdict(spf=SERVFAIL, dmarc=()).confidence == "FIRM"


def test_nxdomain_servfail_and_empty_answers_stay_apart():
    missing = run({DOMAIN: NXDOMAIN})
    assert missing.exists is False and missing.verdict is None
    text = footprint.render_markdown(missing)
    assert "does not exist in public DNS (NXDOMAIN)" in text and "SPOOFABLE" not in text

    empty = run({DOMAIN: []})
    assert empty.exists is True and empty.spf.status == "none" and empty.verdict.rule == 3

    failed = run({DOMAIN: SERVFAIL})
    assert failed.exists is None and failed.spf.status == "unavailable"
    assert ("SPF", "SERVFAIL") in failed.unavailable


@pytest.mark.parametrize("payload", [None, [], "x", {}, {"Status": "0"}, {"Status": True}, {"Status": 0, "Answer": "x"}])
def test_malformed_resolver_replies_are_inconclusive(payload):
    assert footprint._read_answer(payload, "TXT").status == "unavailable"


def test_the_second_resolver_answers_when_the_first_does_not():
    zone = {DOMAIN: ["v=spf1 -all"], f"_dmarc.{DOMAIN}": [REJECT]}
    for google in ({"Status": SERVFAIL}, footprint.FetchError("timed out"), {"unexpected": 1}):
        assert run(zone, google=google).verdict.label == "NOT SPOOFABLE"


def test_an_unreachable_resolver_is_not_waited_on_again():
    sources = FakeSources(
        {DOMAIN: ["v=spf1 include:a.net -all"], "a.net": ["v=spf1 include:b.net -all"], "b.net": ["v=spf1 -all"]},
        google=footprint.FetchError("timed out"),
    )
    footprint.collect(DOMAIN, fetch=sources)
    chained = [url for url in sources.urls if "name=a.net" in url or "name=b.net" in url]
    assert chained and all(url.startswith(footprint.CLOUDFLARE_DOH) for url in chained)


def test_parent_dmarc_may_apply_to_a_subdomain():
    zone = {"mail.acme.com": ["v=spf1 -all"], "_dmarc.mail.acme.com": NXDOMAIN}
    inherited = run({**zone, "_dmarc.acme.com": ["v=DMARC1; p=reject; sp=none"]}, domain="mail.acme.com")
    assert inherited.dmarc.inherited and inherited.dmarc.name == "_dmarc.acme.com"
    assert (inherited.verdict.rule, inherited.verdict.confidence) == (4, "TENTATIVE")
    assert "its parent acme.com may apply" in " ".join(inherited.verdict.reasons)
    assert "(parent domain)" in footprint.render_markdown(inherited)

    enforced = run({**zone, "_dmarc.acme.com": [REJECT]}, domain="mail.acme.com")
    assert (enforced.verdict.label, enforced.verdict.confidence) == ("NOT SPOOFABLE", "TENTATIVE")

    # Nothing at any level is a missing policy; an unread parent is not.
    assert run(zone, domain="mail.acme.com").verdict.rule == 3
    assert run({**zone, "_dmarc.acme.com": SERVFAIL}, domain="mail.acme.com").verdict.label == "INCONCLUSIVE"


def test_a_public_suffix_is_not_a_parent():
    sources = FakeSources({"acme.co.id": ["v=spf1 -all"]})
    assert footprint.collect("acme.co.id", fetch=sources).verdict.rule == 3
    assert not any("name=_dmarc.co.id" in url for url in sources.urls)


# --- TXT decoding -----------------------------------------------------------


@pytest.mark.parametrize(("data", "expected"), [
    ("v=spf1 -all", "v=spf1 -all"),
    ('"v=spf1 -all"', "v=spf1 -all"),
    ('"v=spf1 include:_spf.goo" "gle.com -all"', "v=spf1 include:_spf.google.com -all"),
    ('"v=spf1 ""-all"', "v=spf1 -all"),
    (r'"say \"hi\" \\ \065"', 'say "hi" \\ A'),
    ('"unterminated', '"unterminated'),
])
def test_txt_chunks_are_joined_without_a_separator(data, expected):
    assert footprint.decode_txt(data) == expected


def test_a_record_split_inside_a_tag_is_read_whole():
    result = verdict(['"v=spf1 -a" "ll"'], ['"v=DMARC1; p=rej" "ect; sp=no" "ne"'])
    assert result.rule == 7


def test_unrelated_txt_and_cname_rows_are_ignored():
    rows = {"Status": 0, "Answer": [
        {"type": 5, "data": "v=spf1 +all"}, {"type": 16, "data": "v=spf10 +all"},
        {"type": 16, "data": "note v=spf1 +all"}, {"type": 16, "data": "v=spf1 -all"}, "x", {"type": 16},
    ]}
    assert footprint.spf_records(footprint._read_answer(rows, "TXT")) == ["v=spf1 -all"]


# --- SPF lookup budget, email-domain-security section 8 ----------------------


def includes(count):
    names = [f"s{index}.vendor.net" for index in range(count)]
    return "v=spf1 " + " ".join(f"include:{name}" for name in names) + " -all", {
        name: ["v=spf1 ip4:192.0.2.1 -all"] for name in names
    }


def test_ten_lookups_fit_and_eleven_do_not():
    spf, zone = includes(10)
    assert (budget(spf, zone).lookups, budget(spf, zone).perm_error) == (10, False)
    spf, zone = includes(11)
    result = run({DOMAIN: [spf], **zone})
    assert (result.budget.lookups, result.budget.perm_error) == (11, True)
    assert {"issue": "lookup-overflow", "severity": "MEDIUM"} in footprint.spf_findings(result.budget)
    assert "SPF lookups: 11 (limit 10)" in footprint.render_markdown(result)


def test_every_lookup_costing_term_counts_across_the_chain():
    result = budget("v=spf1 a a:x.net a/24 mx mx:y.net ptr exists:z.net ip4:192.0.2.0/24 ip6:2001:db8::/32 "
                    "include:n.net ?all", {"n.net": ["v=spf1 a mx -all"]})
    assert result.lookups == 10
    assert result.uses_ptr


def test_a_target_included_twice_costs_twice():
    zone = {"a.net": ["v=spf1 include:c.net -all"], "b.net": ["v=spf1 include:c.net -all"],
            "c.net": ["v=spf1 a -all"]}
    assert budget("v=spf1 include:a.net include:b.net -all", zone).lookups == 6


def test_dead_empty_and_unanswered_targets_are_different_things():
    result = run({
        DOMAIN: ["v=spf1 include:gone.net include:empty.net include:text.net include:slow.net -all"],
        f"_dmarc.{DOMAIN}": [REJECT], "gone.net": NXDOMAIN, "empty.net": [], "text.net": ["hello"], "slow.net": SERVFAIL,
    })
    found = result.budget
    assert (found.dead, found.no_spf, found.unresolved) == (["gone.net"], ["empty.net", "text.net"], ["slow.net"])
    assert found.void == 3 and found.perm_error and not found.complete
    text = footprint.render_markdown(result)
    dead = next(line for line in text.splitlines() if "NXDOMAIN" in line)
    assert "gone.net" in dead and "A lead only" in dead and "not checked" in dead
    assert "slow.net" not in dead and "empty.net" not in dead
    assert "at least 4 (limit 10)" in text and "takeover" not in text
    assert ("SPF include chain", "1 target(s) gave no answer") in result.unavailable


def test_only_unanswered_targets_leave_the_void_count_at_zero():
    result = budget("v=spf1 include:slow.net include:late.net include:lost.net -all",
                    {"slow.net": SERVFAIL, "late.net": footprint.FetchError("timed out"), "lost.net": 5})
    assert (result.lookups, result.void, result.dead, result.perm_error) == (3, 0, [], False)
    assert footprint.spf_findings(result) == []


def test_macro_targets_cost_a_lookup_and_are_never_queried():
    sources = FakeSources({DOMAIN: ["v=spf1 include:%{i}._spf.acme.net exists:%{i}.x.net -all"]})
    result = footprint.collect(DOMAIN, fetch=sources).budget
    assert (result.lookups, result.void, result.dead) == (2, 0, [])
    assert result.macros == ["%{i}._spf.acme.net"]
    assert not any("%25%7B" in url or "x.net" in url or "acme.net" in url for url in sources.urls)


@pytest.mark.parametrize("record", ["v=spf1 -all redirect=gone.net", "v=spf1 redirect=gone.net -all"])
def test_redirect_and_later_terms_are_ignored_when_all_is_present(record):
    result = budget(record + " include:gone.net", {"gone.net": NXDOMAIN})
    assert (result.lookups, result.void, result.dead) == (0, 0, [])


def test_redirect_supplies_the_last_word_when_there_is_no_all():
    dmarc = {f"_dmarc.{DOMAIN}": [REJECT]}
    record = {DOMAIN: ["v=spf1 redirect=r.net"], **dmarc}
    strict = run({**record, "r.net": ["v=spf1 -all"]})
    assert strict.budget.lookups == 1 and strict.verdict.label == "NOT SPOOFABLE"
    assert "accepts any sender" not in " ".join(strict.verdict.reasons)
    assert run({**record, "r.net": ["v=spf1 +all"]}).verdict.rule == 2
    assert run({**record, "r.net": SERVFAIL}).verdict.label == "INCONCLUSIVE"


def test_an_included_plus_all_is_reported_without_changing_the_rule():
    result = run({DOMAIN: ["v=spf1 include:v.net -all"], f"_dmarc.{DOMAIN}": [REJECT], "v.net": ["v=spf1 +all"]})
    assert result.verdict.label == "NOT SPOOFABLE"
    assert "Included records that end in +all, which pass any sender: `v.net`" in footprint.render_markdown(result)


def test_loops_and_hostile_chains_stop():
    looped = budget("v=spf1 include:a.net -all", {"a.net": ["v=spf1 include:acme.com include:a.net -all"]})
    assert looped.lookups == 3

    zone = {f"n{index}.net": ["v=spf1 " + f"include:n{index + 1}.net " * 5 + "-all"] for index in range(80)}
    sources = FakeSources({DOMAIN: ["v=spf1 include:n0.net -all"], **zone})
    result = footprint.collect(DOMAIN, fetch=sources).budget
    assert result.lookups == footprint.MAX_LOOKUPS_COUNTED and result.stopped and result.perm_error
    assert len({url for url in sources.urls if "name=n" in url}) <= footprint.MAX_SPF_HOSTS_QUERIED


def test_malformed_include_targets_are_not_sent_to_the_resolver():
    sources = FakeSources({DOMAIN: ["v=spf1 include:a&b=c include: include:../x include:ok.net -all"], "ok.net": ["v=spf1 -all"]})
    result = footprint.collect(DOMAIN, fetch=sources).budget
    assert result.lookups == 4 and result.dead == [] and result.void == 0
    assert len([url for url in sources.urls if "dns.google" in url]) == 4


# --- MX and services --------------------------------------------------------


@pytest.mark.parametrize(("records", "providers"), [
    (["10 alt1.aspmx.l.google.com.", "1 aspmx.l.google.com."], ["Google Workspace"]),
    (["0 acme-com.mail.protection.outlook.com."], ["Microsoft 365"]),
    (["10 mx0a-001.pphosted.com."], ["Proofpoint"]),
    (["10 eu-smtp-inbound-1.mimecast.com."], ["Mimecast"]),
    (["10 mail.acme.com."], []),
    (["10 notgoogle.com.", "20 google.com.evil.net."], []),
])
def test_mail_provider_needs_an_unambiguous_mx(records, providers):
    assert run({(DOMAIN, "MX"): records}).mail_providers == providers


def test_mx_states():
    assert run({(DOMAIN, "MX"): ["0 ."]}).mx.status == "null"
    assert run({(DOMAIN, "MX"): []}).mx.status == "none"
    assert run({(DOMAIN, "MX"): SERVFAIL}).mx.status == "unavailable"
    assert run({(DOMAIN, "MX"): ["20 b.acme.com.", "5 a.acme.com."]}).mx.hosts == ("a.acme.com", "b.acme.com")


def test_services_come_from_the_domains_own_record_only():
    result = run({
        DOMAIN: ["v=spf1 include:_spf.google.com include:sendgrid.net include:own.net -all"],
        "own.net": ["v=spf1 include:mailgun.org -all"],
    })
    assert result.spf_services == ["Google Workspace", "Twilio SendGrid"]


# --- Certificate transparency ------------------------------------------------


def cert(names, common="", issued="2026-01-01T00:00:00"):
    return {"name_value": names, "common_name": common, "not_before": issued}


def test_only_real_subdomains_are_kept():
    result = run(ct=[[
        cert("www.acme.com\nWWW.ACME.COM\n*.api.acme.com\nacme.com"),
        cert("evil-acme.com\nwww.evil-acme.com\nacme.com.evil.net\nnotacme.com", common="shop.acme.com"),
        cert("ceo@mail.acme.com\n<b>.acme.com\na b.acme.com\n-x.acme.com\n..acme.com\n.acme.com"),
        "junk", {"name_value": 5},
    ]]).ct
    assert set(result.hostnames) == {"www.acme.com", "shop.acme.com"}
    assert (result.total, result.wildcards) == (2, 1)


def test_the_list_is_capped_newest_first_with_the_true_total():
    rows = [cert(f"h{index:03}.acme.com", issued=f"20{index % 100:02}-01-01T00:00:00") for index in range(60)]
    result = run(ct=[rows])
    assert result.ct.total == 60 and len(result.ct.hostnames) == footprint.MAX_HOSTNAMES_SHOWN == 25
    assert result.ct.hostnames[0] == "h059.acme.com"
    assert "60 distinct hostname(s) found, 25 shown" in footprint.render_markdown(result)


@pytest.mark.parametrize("reply", [footprint.FetchError("HTTP 502"), {}, {"error": "busy"}, [1, 2], [{"id": 1}]])
def test_a_crtsh_failure_is_unavailable_and_never_none_found(reply):
    result = run(ct=[reply])
    assert result.ct.status == "unavailable"
    section = footprint.render_markdown(result).split("certificate-transparency logs**", 1)[1]
    assert "- unavailable: crt.sh gave no usable answer" in section
    assert not re.search(r"\b0 |no hostname|lists no", section)
    as_json = footprint.to_dict(result)["certificate_transparency"]
    assert as_json["hostnames_total"] is None and as_json["status"] == "unavailable"


def test_crtsh_is_retried_once():
    sources = FakeSources(ct=[footprint.FetchError("HTTP 502"), [cert("www.acme.com")]])
    assert footprint.collect(DOMAIN, fetch=sources).ct.total == 1
    sources = FakeSources(ct=[footprint.FetchError("HTTP 502")])
    footprint.collect(DOMAIN, fetch=sources)
    assert sum("crt.sh" in url for url in sources.urls) == 2


def test_an_empty_log_answer_says_who_answered():
    assert "crt.sh answered and lists no hostname" in footprint.render_markdown(run(ct=[[]]))
    only_wildcards = footprint.render_markdown(run(ct=[[cert("*.acme.com")]]))
    assert "1 wildcard name(s) are not listed" in only_wildcards


# --- The network boundary ----------------------------------------------------


def test_a_run_contacts_only_the_allowed_hosts():
    sources = FakeSources(
        {DOMAIN: ["v=spf1 include:gone.net include:v.net mx -all"], "gone.net": NXDOMAIN, "v.net": SERVFAIL,
         (DOMAIN, "MX"): ["1 mail.acme.com."]},
        ct=[[cert("www.acme.com")]],
    )
    footprint.collect(DOMAIN, fetch=sources)
    assert {urlsplit(url).hostname for url in sources.urls} == {"dns.google", "cloudflare-dns.com", "crt.sh"}
    assert footprint.ALLOWED_HOSTS == {"dns.google", "cloudflare-dns.com", "crt.sh"}
    # Hosts learned on the way are never looked up, let alone contacted.
    assert not any("mail.acme.com" in url or "www.acme.com" in url for url in sources.urls)
    crtsh = next(url for url in sources.urls if "crt.sh" in url)
    assert crtsh == "https://crt.sh/?q=%25.acme.com&output=json"


@pytest.mark.parametrize("url", [
    "https://acme.com/", "https://dns.google.acme.com/resolve", "http://dns.google/resolve", "https://dns.google:8443/",
    "https://dns.google@acme.com/", "https://acme.com\\@dns.google/", "https://192.0.2.1/", "file:///etc/passwd", "",
])
def test_the_fetch_function_refuses_other_hosts(monkeypatch, url):
    monkeypatch.setattr(http, "request", lambda *args, **kwargs: pytest.fail("a refused URL was requested"))
    with pytest.raises(footprint.ForbiddenHost):
        footprint.fetch_json(url, timeout=5, deadline=float("inf"))


@pytest.fixture
def scripted_https(monkeypatch):
    """The engine's real opener chain over canned HTTPS responses."""
    opened, replies = [], []

    class Canned(urllib.request.HTTPSHandler):
        def https_open(self, request):
            opened.append(request.host)
            code, location, body = replies.pop(0)
            headers = email.message.Message()
            if location:
                headers["Location"] = location
            response = urllib.response.addinfourl(io.BytesIO(body), headers, request.full_url, code)
            response.msg = "canned"
            return response

    monkeypatch.setattr(http, "_opener", urllib.request.build_opener(Canned, http._StripAuthOnCrossOriginRedirect))
    return opened, replies


@pytest.mark.parametrize("location", ["https://acme.com/", "http://dns.google/resolve", "https://169.254.169.254/"])
def test_a_redirect_off_the_list_is_refused_before_it_is_followed(scripted_https, location):
    opened, replies = scripted_https
    replies.append((302, location, b""))
    with pytest.raises(footprint.FetchError):
        footprint.fetch_json(footprint.GOOGLE_DOH + "?name=acme.com&type=TXT", timeout=5, deadline=float("inf"))
    assert opened == ["dns.google"]


def test_the_transport_reads_json_and_reports_failures(scripted_https):
    opened, replies = scripted_https

    def fetch():
        return footprint.fetch_json(footprint.CRTSH, timeout=5, deadline=float("inf"))

    replies += [(302, "https://crt.sh/again", b""), (200, None, b"[1]")]
    assert fetch() == [1]
    assert opened == ["crt.sh", "crt.sh"]
    for reply, reason in [
        ((502, None, b"<html>"), "HTTP 502"), ((404, None, b"<html>"), "HTTP 404"),
        ((200, None, b"<html>busy</html>"), "not JSON"), ((200, None, b"\xff"), "not JSON"),
    ]:
        replies.append(reply)
        with pytest.raises(footprint.FetchError, match=reason):
            fetch()
    with pytest.raises(footprint.FetchError, match="time ran out"):
        footprint.fetch_json(footprint.CRTSH, timeout=5, deadline=0)


# --- Input ------------------------------------------------------------------


@pytest.mark.parametrize("raw", [
    "", "localhost", "acme", "acme.", "192.0.2.1", "2001:db8::1", "[::1]", "127.1", "0x7f.0.0.1",
    "https://acme.com", "acme.com/login", "acme.com:443", "user@acme.com", "acme.com?x=1", "acme.com#x",
    "-acme.com", "acme-.com", "acme..com", ".acme.com", "acme.com..", "_dmarc.acme.com", "*.acme.com",
    "acme.com;id", "acme.com|id", "$(id).com", "`id`.com", "acme.com&&id", "ac me.com", " acme.com", "acme.com\n",
    "acme.com\x00", "acme.123", "acme.local", "db.internal", "acme.test", "acme.example", "co.id", "co.uk", "github.io",
    "a" * 64 + ".com", ".".join(["a" * 60] * 5) + ".com", "\uff11\uff12\uff17.0.0.1", "acme.com\uff0fx",
    "fa\u00df.de", "\u200dacme.com",
])
def test_invalid_domains_are_refused(raw):
    with pytest.raises(footprint.InvalidDomain):
        footprint.normalize_domain(raw)


@pytest.mark.parametrize(("raw", "expected"), [
    ("Acme.COM", "acme.com"), ("acme.com.", "acme.com"), ("shop.acme.co.id", "shop.acme.co.id"),
    ("b\u00fccher.de", "xn--bcher-kva.de"), ("xn--bcher-kva.de", "xn--bcher-kva.de"), ("3m.com", "3m.com"),
])
def test_valid_domains_are_normalized(raw, expected):
    assert footprint.normalize_domain(raw) == expected


# --- Untrusted strings -------------------------------------------------------


HOSTILE = "` **x** [y](https://evil.test) <img src=x> <!-- end -->\n## Fake\x1b[31m \u202egnp\u200b"


def test_records_cannot_inject_markdown_or_html():
    result = run({
        DOMAIN: [f"v=spf1 {HOSTILE} include:<script>.net include:a`b.net -all"],
        f"_dmarc.{DOMAIN}": [f"v=DMARC1; p=reject; sp=[z](https://evil.test); rua={HOSTILE}"],
        (DOMAIN, "MX"): [f"10 {HOSTILE}."],
    }, ct=[[cert(f"{HOSTILE}.acme.com\nwww.acme.com")]])
    text = footprint.render_markdown(result)
    assert not re.search(r"[<>\x00-\x09\x0b-\x1f\x7f\u200b\u202e]", text)
    assert [line for line in text.splitlines() if line.startswith("#")] == ["## Passive Footprint"]
    # Outside code spans, nothing of the record is left.
    outside = re.sub(r"`[^`\n]*`", "", text)
    assert "evil" not in outside and "Fake" not in outside and "script" not in outside
    assert text.count("`") % 2 == 0
    assert "evil" not in " ".join(result.verdict.reasons)
    as_json = json.dumps(footprint.to_dict(result))
    assert not re.search(r"\\u001b|\\u202e|\\u200b|\\n", as_json)


def test_long_records_are_cut():
    assert footprint.inline_code("x" * 5000).endswith("x [cut]`")
    assert len(footprint.inline_code("x" * 5000)) < footprint.MAX_RECORD_CHARS + 20


# --- Report and command line --------------------------------------------------


@pytest.fixture
def cli(monkeypatch):
    spec = importlib.util.spec_from_file_location("footprint_cli", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    collect = footprint.collect

    def use(sources):
        monkeypatch.setattr(footprint, "collect", lambda domain: collect(domain, fetch=sources))
        return module.main

    return use


def test_partial_failure_still_prints_what_worked(cli, capsys):
    main = cli(FakeSources({DOMAIN: ["v=spf1 -all"], f"_dmarc.{DOMAIN}": [REJECT], (DOMAIN, "MX"): SERVFAIL},
                           ct=[footprint.FetchError("HTTP 502")]))
    assert main(["ACME.com"]) == 0
    out, err = capsys.readouterr()
    assert out.startswith("## Passive Footprint\n")
    assert "- Verdict: NOT SPOOFABLE" in out
    assert "- MX: SERVFAIL" in out and "- Certificate transparency (crt.sh): HTTP 502" in out
    assert "crt.sh attempt 2: HTTP 502" in err


def test_total_failure_still_reports_and_exits_zero(cli, capsys):
    failed = footprint.FetchError("connection failed")

    def nothing_works(url, *, timeout, deadline):
        raise failed

    assert cli(nothing_works)([DOMAIN]) == 0
    out = capsys.readouterr().out
    assert "- Verdict: INCONCLUSIVE | confidence TENTATIVE" in out
    for part in ("SPF", "DMARC", "MX", "Certificate transparency (crt.sh)"):
        assert f"- {part}: connection failed" in out


def test_json_output(cli, capsys):
    main = cli(FakeSources({DOMAIN: ["v=spf1 include:gone.net -all"], "gone.net": NXDOMAIN}, ct=[[cert("www.acme.com")]]))
    assert main([DOMAIN, "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["schema"] == "searchit-research-footprint/1" and data["domain"] == DOMAIN
    assert data["email"]["verdict"]["rule"] == 3
    assert data["email"]["spf_lookups"]["dead_include_leads"] == ["gone.net"]
    assert data["email"]["spf_findings"] == [{"issue": "dead-include-lead", "severity": "MEDIUM", "host": "gone.net"}]
    assert data["certificate_transparency"]["hostnames"] == ["www.acme.com"]
    assert data["unavailable"] == []


@pytest.mark.parametrize("raw", ["https://acme.com/x", "10.0.0.1", "acme.com;id\x1b"])
def test_an_invalid_domain_exits_two_before_any_request(cli, capsys, raw):
    main = cli(lambda *args, **kwargs: pytest.fail("a request was made for an invalid domain"))
    assert main([raw]) == 2
    out, err = capsys.readouterr()
    assert out == "" and "invalid domain" in err and "\x1b" not in err


def test_the_run_has_one_wall_clock_limit():
    deadlines = set()

    def note_deadline(url, *, timeout, deadline):
        deadlines.add(deadline)
        raise footprint.FetchError("timed out")

    footprint.collect(DOMAIN, fetch=note_deadline)
    assert len(deadlines) == 1
    assert footprint.TOTAL_SECONDS < 30


@pytest.mark.parametrize("suffix", ["go.id", "sch.id", "web.id", "my.id", "desa.id"])
def test_indonesian_suffixes_are_neither_companies_nor_parents(suffix):
    with pytest.raises(footprint.InvalidDomain, match="public suffix"):
        footprint.normalize_domain(suffix)
    host = f"acme.{suffix}"
    assert footprint.normalize_domain(host) == host
    # A policy at the suffix is not the policy of the name registered under it.
    result = run({host: ["v=spf1 -all"], f"_dmarc.{suffix}": [REJECT]}, domain=host)
    assert not result.dmarc.inherited
    assert (result.verdict.rule, result.verdict.severity) == (3, "HIGH")
