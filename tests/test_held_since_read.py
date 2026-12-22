from dataclasses import replace
from pathlib import Path

import pytest
from sample_link import LINK

import tadu.held_since_read
from tadu.held_since_read import held_since_read
from tadu.invalid_link_advice import INVALID_LINK_ADVICE
from tadu.remote_tip import RemoteTip
from tadu.source_link import SourceLink


def held(
    monkeypatch: pytest.MonkeyPatch,
    links: tuple[SourceLink, ...],
    now: dict[str, str | None],
    seen: set[tuple[str, str]],
) -> str | None:
    """What is said of LINK when this is what the remote has `now`."""
    broken = tuple((name, "not JSON") for name in now)
    monkeypatch.setattr(tadu.held_since_read, "read_source_links", lambda _: (links, broken))
    monkeypatch.setattr(tadu.held_since_read, "invalid_link_sources", lambda _: now)
    return held_since_read(RemoteTip(Path(), "main", "0" * 40, ""), LINK, seen, {})


def test_what_holds_a_link_and_what_lets_it_go(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: set[tuple[str, str]] = set()
    assert held(monkeypatch, (LINK,), {}, seen) is None
    said = held(monkeypatch, (LINK,), {"z.json": None}, seen)
    assert (
        said == f"an invalid file in source-links/ may be about this source: {INVALID_LINK_ADVICE}"
    )
    assert seen == {("z.json", "not JSON")}
    two = (LINK, replace(LINK, name="1c7a.json"))
    said = str(held(monkeypatch, two, {}, seen))
    assert "0b6f.json, 1c7a.json" in said
    assert "merge their `tasks` into one file, delete the others from source-links/, push" in said
    for links in ((), (replace(LINK, revision="r2"),)):
        assert "changed during this run" in str(held(monkeypatch, links, {}, seen))
