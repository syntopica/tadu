import re
from collections.abc import Callable
from datetime import date
from pathlib import Path

from tadu.read_open_items import read_open_items
from tadu.scan_items import scan_items


def states(marks: str) -> Callable[[re.Match[str]], bool]:
    return lambda match: match.group(1) in marks


def test_open_items_with_fields_and_derived_keys() -> None:
    lines = [
        "# TODO",
        "",
        "- [ ] Same.",
        "",
        "- [~] Same.",
        "",
        "  ID: t-55161023-f3a9-43a3-94df-589ca752fa13",
        "",
        "- [ ] Same.",
        "  - [ ] nested step",
        "```",
        "- [ ] fenced",
        "```",
    ]
    items = scan_items(lines, "shop", "TODO.md", states(" ~!"))
    assert [(i.line, i.end_line, i.state, i.stable) for i in items] == [
        (3, 3, " ", False),
        (5, 7, "~", True),
        (9, 10, " ", False),
    ]
    assert items[1].key == "t-55161023-f3a9-43a3-94df-589ca752fa13"
    assert items[0].key != items[2].key
    assert scan_items(lines, "shop", "TODO.md", states(" ~!"))[0].key == items[0].key
    assert items[2].text == "- [ ] Same.\n  - [ ] nested step"


def test_closed_items_are_filtered_but_counted_and_day_parsed() -> None:
    lines = ["- [x] 2026-11-01 — Same.", "- [ ] Same.", "- [-] 2026-13-45 — Bad."]
    (item,) = scan_items(lines, "shop", "TODO.md", states(" "))
    both = scan_items(lines, "shop", "TODO.md", states(" x-"))
    assert item.key == both[1].key != both[0].key
    assert both[0].day == date(2026, 11, 1)
    assert both[0].title == "Same."
    assert both[2].day is None


def test_crlf_titles_and_fields_have_no_carriage_return(tmp_path: Path) -> None:
    (tmp_path / "TODO.md").write_bytes(b"- [ ] Fix it.\r\n\r\n  Priority: high\r\n")
    (item,) = read_open_items(tmp_path, ".", "shop")
    assert item.title == "Fix it."
    assert item.fields.priority == "high"


def test_wrapped_titles_feed_the_item_and_its_key() -> None:
    lines = ["- [ ] Fix the", "  checkout.", "- [ ] Fix the", "  checkout."]
    first, second = scan_items(lines, "shop", "TODO.md", states(" "))
    assert first.title == "Fix the checkout."
    assert first.key != second.key
    assert (
        scan_items(["- [ ] Fix the checkout."], "shop", "TODO.md", states(" "))[0].key == first.key
    )


def test_an_item_not_kept_is_not_built_but_still_counts_for_keys() -> None:
    lines = ["- [x] 2026-01-01 — Same title.", "- [x] 2026-11-01 — Same title.", "  Labels: a"]
    everything = scan_items(lines, "shop", "TODO_LOG.md", states("x"))
    recent = scan_items(lines, "shop", "TODO_LOG.md", lambda match: match.group(2) >= "2026-06-01")
    assert [item.line for item in recent] == [2]
    assert recent[0].key == everything[1].key
    assert recent[0].key != everything[0].key


def test_a_byte_order_mark_hides_no_item(tmp_path: Path) -> None:
    (tmp_path / "TODO.md").write_bytes(b"\xef\xbb\xbf- [ ] First.\n- [ ] Second.\n")
    items = read_open_items(tmp_path, ".", "shop")
    assert [item.title for item in items] == ["First.", "Second."]
    assert not items[0].text.startswith("\ufeff")
