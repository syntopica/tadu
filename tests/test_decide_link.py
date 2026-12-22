import pytest
from sample_link import LINK

from tadu.decide_link import decide_link
from tadu.provider_item import ProviderItem
from tadu.remote_task import RemoteTask


def item(state: str, revision: str | None = "r1") -> ProviderItem:
    return ProviderItem("a", state, revision, None, ())


def tasks(*states: str) -> tuple[RemoteTask, ...]:
    return tuple(
        RemoteTask(state, "shop: two files" if state == "unreadable" else None) for state in states
    )


# in the order of the spec's table: the first row that matches wins
CASES: list[tuple[ProviderItem | str, tuple[str, ...], tuple[str, bool]]] = [
    ("timed out", ("done",), ("provider_failed", True)),
    (item("unknown", None), ("done",), ("provider_failed", True)),
    (item("missing", None), ("done",), ("missing", True)),
    (item("completed", "r2"), ("done", "cancelled"), ("settled", False)),
    (item("completed"), ("done", "open"), ("tasks_not_closed", True)),
    (item("completed"), ("absent",), ("tasks_not_closed", True)),
    (item("completed"), ("unreadable",), ("tasks_not_closed", True)),
    (item("open", "r2"), ("done",), ("held", True)),
    (item("open"), ("cancelled", "unreadable"), ("cancelled", True)),
    (item("open"), ("unreadable", "open"), ("unreadable", True)),
    (item("open"), ("open", "done"), ("waiting", False)),
    (item("open"), ("absent", "done"), ("waiting", False)),
    (item("open"), ("done", "done"), ("due", True)),
]


@pytest.mark.parametrize(("found", "states", "expected"), CASES)
def test_the_first_row_that_matches(
    found: ProviderItem | str, states: tuple[str, ...], expected: tuple[str, bool]
) -> None:
    row = decide_link(LINK, found, tasks(*states))
    assert (row.code, row.person) == expected


def test_the_detail_says_why() -> None:
    assert decide_link(LINK, "timed out", tasks("done")).detail == "timed out"
    for found in (item("open"), item("completed")):
        assert "two files" in decide_link(LINK, found, tasks("unreadable")).detail


def test_the_detail_names_the_next_step() -> None:
    held = decide_link(LINK, item("open", "r2"), tasks("done")).detail
    assert "`tadu release` it, or `tadu adopt` it again with an open task" in held
    assert "`tadu release` it" in decide_link(LINK, item("missing", None), tasks("done")).detail
    cancelled = decide_link(LINK, item("open"), tasks("cancelled")).detail
    assert "close the source in its own system, or `tadu release` it" in cancelled
