"""The free web backends return more as the run goes deeper; paid ones do not."""

import pytest

from lib import grounding

RANGE = ("2026-12-03", "2027-01-02")


@pytest.mark.parametrize(("depth", "expected"), [("quick", 5), ("default", 10), ("deep", 20), (None, None)])
@pytest.mark.parametrize(("backend", "target"), [
    ("parallel-mcp", (grounding.parallel_mcp, "search")),
    ("keyless", (grounding.web_search_keyless, "keyless_search")),
])
def test_free_backends_follow_the_run_depth(monkeypatch, depth, expected, backend, target):
    seen = {}
    monkeypatch.setattr(*target, lambda *args, **kwargs: (seen.update(kwargs), ([], {}))[1])
    grounding.web_search("uv", RANGE, {"_web_depth": depth} if depth else {}, backend=backend)
    assert seen.get("count") == expected


def test_a_paid_backend_keeps_its_own_count(monkeypatch):
    seen = {}
    monkeypatch.setattr(grounding, "exa_search", lambda *args, **kwargs: (seen.update(kwargs), ([], {}))[1])
    grounding.web_search("uv", RANGE, {"EXA_API_KEY": "dummy", "_web_depth": "deep"}, backend="exa")
    assert "count" not in seen
