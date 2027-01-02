"""The free hosted search that runs when the other engines refuse a network."""

import io
import urllib.error
from datetime import date

import pytest

from lib import parallel_mcp, reddit_discover, reddit_hydrate, reddit_refs, web_search_keyless as keyless

WINDOW = ("2026-12-03", "2027-01-02")


@pytest.fixture
def ladder(monkeypatch):
    """Every HTML engine refuses; the hosted client records its calls."""
    calls, state = [], {"rows": [], "error": []}

    def search(query, date_range, api_key=None, count=5, **options):
        calls.append({"query": query, "range": date_range, "key": api_key, "count": count, **options})
        if state["error"]:
            raise state["error"].pop(0)
        return [dict(row) for row in state["rows"]], {}

    monkeypatch.setattr(parallel_mcp, "search", search)
    for rung in ("_brave_rung", "_ddg_rung", "_startpage_rung"):
        monkeypatch.setattr(keyless, rung, lambda *args, **kwargs: ([], keyless.THROTTLED))
    keyless.reset_rung_health()
    monkeypatch.setattr(keyless, "_hosted_enabled", True)
    yield calls, state
    keyless.reset_rung_health()


def row(**fields):
    return {"title": "T", "url": "https://example.com/a", "snippet": "", "date": "2026-12-20", **fields}


def test_it_runs_last_and_needs_no_key(ladder):
    calls, state = ladder
    state["rows"] = [row()]
    items, artifact = keyless.keyless_search("uv", WINDOW, {}, 10)
    assert [item["url"] for item in items] == ["https://example.com/a"]
    assert artifact["keyless_backend"] == "parallel"
    assert list(artifact["keyless_rungs"]) == ["ddg", "startpage", "parallel"]
    assert calls[0]["key"] is None and calls[0]["count"] == 10
    assert "keep_undated" not in calls[0]


def test_it_stays_out_when_an_engine_served_or_it_is_off(ladder, monkeypatch):
    calls, _ = ladder
    monkeypatch.setattr(keyless, "_ddg_rung", lambda *args, **kwargs: ([row()], keyless.OK))
    keyless.keyless_search("uv", WINDOW, {})
    monkeypatch.setattr(keyless, "_ddg_rung", lambda *args, **kwargs: ([], keyless.THROTTLED))
    monkeypatch.setattr(keyless, "_hosted_enabled", False)
    assert keyless.keyless_search("uv", WINDOW, {})[0] == []
    assert calls == []


def test_a_reddit_search_asks_for_the_window_and_keeps_undated_rows(ladder):
    calls, _ = ladder
    keyless.keyless_search("site:reddit.com passkeys", WINDOW, {}, 20)
    assert calls[0]["keep_undated"] is True
    assert "2026-12-03 through 2027-01-02" in calls[0]["objective"]
    assert calls[0]["extra_queries"] == (
        "site:reddit.com passkeys January 2027", "site:reddit.com passkeys December 2026",
    )


@pytest.mark.parametrize(("errors", "expected", "tries"), [
    ([RuntimeError("dropped")], keyless.EMPTY, 2),
    ([RuntimeError("dropped"), RuntimeError("dropped")], keyless.ERROR, 2),
    ([urllib.error.HTTPError("u", 429, "slow", {}, io.BytesIO())], keyless.THROTTLED, 1),
    ([urllib.error.HTTPError("u", 403, "no", {}, io.BytesIO())], keyless.BLOCKED, 1),
    ([OSError("down")], keyless.ERROR, 1),
])
def test_failures_are_named_and_only_a_dropped_session_is_retried(ladder, errors, expected, tries):
    calls, state = ladder
    state["error"] = list(errors)
    assert keyless._hosted_rung("uv", 5, date_range=WINDOW) == ([], expected)
    assert len(calls) == tries


SITE = "Reddit - The heart of the internet"
HEADER = "Go to Passkeys r/Passkeys \u2022 2h ago\n\nu/someone\n\n"


@pytest.mark.parametrize(("url", "title", "text", "expected_title", "expected_text"), [
    ("/comments/a1/", "Real title : r/Passkeys", "Body", "Real title", "Body"),
    ("/comments/a1/", SITE, HEADER + "# Passkeys fall short\n\nBody", "Passkeys fall short", "# Passkeys fall short\n\nBody"),
    ("/comments/a1/", SITE, "r/SMRTRabak - MRT trains use Ubuntu r/SMRTRabak - MRT trains use Ubuntu", "MRT trains use Ubuntu", None),
    ("/comments/a1/", SITE, HEADER + "Title under the header\nBody", "Title under the header", "Title under the header\nBody"),
    ("/comments/a1/kai_commuter_t%C3%BCrkiye?sort=new", SITE, "Someone\'s comment", "kai commuter t\u00fcrkiye", "Someone\'s comment"),
    ("/comments/a1/", SITE, "Only a comment here", "", "Only a comment here"),
])
def test_the_real_title_replaces_the_site_title(url, title, text, expected_title, expected_text):
    found, body = reddit_discover._title_and_text("https://www.reddit.com/r/x" + url, title, text)
    assert found == expected_title
    if expected_text is not None:
        assert body == expected_text


@pytest.mark.parametrize(("post_id", "day"), [
    ("1h7hued", "2024-12-05"), ("1sq5wm0", "2026-04-19"), ("1wt3vxb", "2026-09-29"), ("1yfy68j", "2026-12-08"),
    ("1ynezyc", "2026-12-17"), ("1yvk31q", "2026-12-28"),
])
def test_a_thread_id_gives_its_day_within_the_margin(post_id, day):
    # Threads with a known date that are not among the reference points.
    about, margin = reddit_refs.approximate_day(post_id)
    assert abs((about - date.fromisoformat(day)).days) <= margin


def test_later_ids_get_a_wider_margin_and_bad_ids_none():
    near, far = reddit_refs.approximate_day("1yy76o1"), reddit_refs.approximate_day("2a00000")
    assert far[0] > near[0] and far[1] > near[1]
    assert reddit_refs.approximate_day("not an id") is None
    assert reddit_refs.approximate_day("zzzzzzzzzzzzz") is None
    assert reddit_refs.approximate_day("abc12")[0].isoformat() == "2022-12-22"


@pytest.mark.parametrize(("item", "kept"), [
    ({"date": None, "metadata": {"post_id": "1ynezyc"}}, True),
    ({"date": None, "metadata": {"post_id": "1kwjpr0"}}, False),
    ({"date": "2026-12-20", "metadata": {"post_id": "1kwjpr0"}}, True),
    ({"date": None, "metadata": {}}, True),
])
def test_an_undated_old_thread_is_not_shown_as_recent(item, kept):
    assert reddit_hydrate.in_window(item, *WINDOW) is kept


def test_the_excerpt_stands_in_when_the_archive_is_down(monkeypatch):
    ref = reddit_refs.canonical_thread("https://www.reddit.com/r/Passkeys/comments/1ynezyc/")
    ref.title, ref.excerpt = "Passkeys fall short", "What the page said"
    item = reddit_hydrate._from_search_result(ref)
    assert (item["selftext"], item["author"], item["score"]) == ("What the page said", "", None)


def test_an_estimated_date_is_marked_and_gives_way_to_a_real_one():
    ref = reddit_refs.canonical_thread("https://www.reddit.com/r/Passkeys/comments/1ynezyc/")
    item = reddit_hydrate._from_search_result(ref)
    reddit_hydrate._estimate_date(item, *WINDOW)
    assert abs((date.fromisoformat(item["date"]) - date(2026, 12, 17)).days) <= 4
    assert (item["date_confidence"], item["metadata"]["date_basis"]) == ("low", "thread-id")
    reddit_hydrate.merge_post(item, {"date": "2026-12-16", "engagement": {}})
    assert item["date"] == "2026-12-16"
    assert "date_confidence" not in item and "date_basis" not in item["metadata"]


def test_an_estimate_stays_inside_the_window():
    item = {"date": None, "metadata": {"post_id": "1yy76o1"}}
    reddit_hydrate._estimate_date(item, "2026-12-01", "2026-12-29")
    assert item["date"] == "2026-12-29"
    dated = {"date": "2026-12-20", "metadata": {"post_id": "1yy76o1"}}
    reddit_hydrate._estimate_date(dated, *WINDOW)
    assert dated == {"date": "2026-12-20", "metadata": {"post_id": "1yy76o1"}}


def test_a_thread_older_than_the_reference_ids_gets_no_invented_date():
    item = {"date": None, "metadata": {"post_id": "huge01"}}
    reddit_hydrate._estimate_date(item, None, None)
    assert item["date"] is None and "date_confidence" not in item
    assert reddit_hydrate.in_window(item, *WINDOW) is False


@pytest.mark.parametrize(("setting", "expected"), [(None, True), ("on", True), ("off", False), ("0", False)])
def test_the_command_line_turns_it_on_unless_the_setting_says_no(monkeypatch, setting, expected):
    import searchit_research

    class Reached(Exception):
        pass

    def record(enabled):
        seen.append(enabled)
        raise Reached

    seen = []
    monkeypatch.setattr(keyless, "enable_hosted_search", record)
    if setting is not None:
        monkeypatch.setenv("SEARCHIT_RESEARCH_FREE_SEARCH", setting)
    monkeypatch.setattr("sys.argv", ["searchit_research.py", "passkeys", "--emit=compact"])
    with pytest.raises(Reached):
        searchit_research.main()
    assert seen == [expected]
