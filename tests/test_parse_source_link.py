import json
from dataclasses import replace

import pytest

from tadu.linked_task import LinkedTask
from tadu.parse_source_link import parse_source_link
from tadu.source_link import SourceLink
from tadu.source_link_error import SourceLinkError
from tadu.source_link_text import source_link_text

TASK = "t-22222222-2222-4222-8222-222222222222"
MARK = "urn:uuid:11111111-1111-4111-8111-111111111111"
LINK = SourceLink("0b6f.json", "mail:a:b", "r1", (LinkedTask("shop", TASK, MARK),), None)
ENTRY = {"repository": "shop", "task": TASK, "mark": MARK}
GOOD: dict[str, object] = json.loads(source_link_text(LINK))


def test_a_link_survives_the_file() -> None:
    assert parse_source_link("0b6f.json", source_link_text(LINK)) == LINK
    released = replace(LINK, released="2026-12-22")
    assert parse_source_link("0b6f.json", source_link_text(released)) == released


def test_the_longest_revision() -> None:
    longest = replace(LINK, revision="r" * 200)
    assert parse_source_link("0b6f.json", source_link_text(longest)) == longest


@pytest.mark.parametrize(
    "change",
    [
        {"version": 2},
        {"version": True},
        {"tasks": []},
        {"tasks": {}},
        {"tasks": [ENTRY, ENTRY]},
        {"tasks": [{"repository": "shop", "task": "t-1", "mark": MARK}]},
        {"tasks": [{"repository": "shop", "task": TASK, "mark": "https://example.com"}]},
        {"source": "mail"},
        {"source": 1},
        {"source": "mail:\ud800"},
        {"revision": ""},
        {"revision": "r" * 201},
        {"revision": 1},
        {"revision": "\udcff"},
        {"extra": 1},
        {"released": "soon"},
        {"released": None},
    ],
)
def test_a_link_that_is_not_valid(change: dict[str, object]) -> None:
    with pytest.raises(SourceLinkError) as raised:
        parse_source_link("0b6f.json", json.dumps(GOOD | change))
    assert str(raised.value).isprintable()


@pytest.mark.parametrize("key", ["version", "source", "revision", "tasks"])
def test_a_missing_key(key: str) -> None:
    short = {name: value for name, value in GOOD.items() if name != key}
    with pytest.raises(SourceLinkError, match="keys"):
        parse_source_link("0b6f.json", json.dumps(short))


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", "not strict JSON"),
        ("[]", "keys"),
        ('{"a\\u001b": 1, "a\\u001b": 2}', "duplicate key"),
        ("[" * 201 + "]" * 201, "nested deeper than 200 levels"),
    ],
)
def test_text_that_is_no_link(text: str, reason: str) -> None:
    with pytest.raises(SourceLinkError, match=reason) as raised:
        parse_source_link("0b6f.json", text)
    assert str(raised.value).isprintable()
