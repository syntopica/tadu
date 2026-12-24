from datetime import date

from tadu.close_item import close_item
from tadu.closing import Closing

CLOSING = Closing("x", "e", None, None, None, date(2026, 10, 19))


def test_item_moves_from_the_backlog_into_the_log() -> None:
    todo = ["# TODO", "", "## UI", "", "- [ ] a", "  more", "", "- [ ] b", ""]
    log = ["# Log", "", "<!-- tadu:log v1 since 2026-10-01 -->", ""]
    moved = close_item(todo, log, 4, CLOSING)
    assert not isinstance(moved, str)
    new_todo, new_log = moved
    assert new_todo == ["# TODO", "", "## UI", "", "- [ ] b", ""]
    assert new_log[4:] == [
        "## 2026",
        "",
        "### 2026-10",
        "",
        "- [x] 2026-10-19 — **UI:** a",
        "  more",
        "  - Evidence: e",
        "",
    ]


def test_an_entry_never_goes_into_a_fence_the_log_leaves_open() -> None:
    log = ["# Log", "", "<!-- tadu:log v1 since 2026-10-01 -->", "", "```sh", "make", ""]
    refused = close_item(["- [ ] a", ""], log, 0, CLOSING)
    assert isinstance(refused, str)
    assert "code fence open" in refused
