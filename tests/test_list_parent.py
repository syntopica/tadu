"""tadu list --parent: the children of one task."""

import json
from datetime import timedelta
from pathlib import Path

import pytest
from local_today import local_today
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.operation_argv import operation_argv
from tadu.operations import OPERATIONS
from tadu.scope import Scope

ONE, EIGHT = sample_id(1), sample_id(8)
TWIN = "t-00000002-0000-4000-8000-00000000000f"


def closed(days_ago: int) -> str:
    return (local_today() - timedelta(days=days_ago)).isoformat()


@pytest.fixture
def shop(tmp_path: Path) -> str:
    tasks = [
        sample_task(1),
        sample_task(2, parent=ONE),
        sample_task(3, parent=ONE),
        sample_task(4, "done", parent=ONE, closed=closed(1)),
        sample_task(5, "done", parent=ONE, closed=closed(60)),
        sample_task(6, "cancelled", parent=ONE, closed=closed(1)),
        sample_task(7, parent=sample_id(2)),
        sample_task(8, "done", closed=closed(60)),
        sample_task(9, related=[ONE], blocked_by=[ONE], parent=EIGHT),
        sample_task(2, title="Twin", parent=EIGHT) | {"id": TWIN},
    ]
    return str(task_backlog(tmp_path / "shop", tasks))


def children(capsys: pytest.CaptureFixture[str], *argv: str) -> list[int]:
    assert main(["list", *argv, "--json"]) == 0
    keys = [json.loads(line)["key"] for line in capsys.readouterr().out.splitlines()]
    return sorted(int(key[2:10], 16) for key in keys)


@pytest.mark.parametrize(
    ("options", "expected"),
    [
        ((), [2, 3, 4]),
        (("--open",), [2, 3]),
        (("--history",), [2, 3, 4, 5]),
        (("--history", "--include-cancelled"), [2, 3, 4, 5, 6]),
        (("--open", "--limit", "1", "--offset", "1"), [3]),
    ],
)
def test_children_follow_the_other_flags(
    shop: str, capsys: pytest.CaptureFixture[str], options: tuple[str, ...], expected: list[int]
) -> None:
    assert children(capsys, shop, "--parent", ONE, *options) == expected


def test_a_prefix_and_the_printed_key_name_the_parent(
    shop: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert children(capsys, shop, "--parent", "t-00000001") == [2, 3, 4]
    assert children(capsys, shop, "--parent", "shop:t-00000001") == [2, 3, 4]


def test_a_closed_parent_is_known_from_its_open_children(
    shop: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert children(capsys, shop, "--parent", "t-00000008", "--open") == [2, 9]


def test_a_full_id_without_children_lists_nothing(
    shop: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert children(capsys, shop, "--parent", sample_id(3)) == []
    assert children(capsys, shop, "--parent", f"elsewhere:{ONE}") == []


@pytest.mark.parametrize(
    ("key", "message"),
    [
        ("t-0000", "t-0000: give a task id, or at least its first 10 characters"),
        (
            "k-1234567890",
            "k-1234567890: a k- key names an item of a TODO.md backlog; give a task id",
        ),
        ("t-99999999", "t-99999999: no such task"),
        ("elsewhere:t-00000001", "elsewhere:t-00000001: no such task"),
        ("t-00000002", f"t-00000002: matches several tasks: {sample_id(2)}, {TWIN}"),
    ],
)
def test_a_key_that_names_no_one_task_is_refused(
    shop: str, capsys: pytest.CaptureFixture[str], key: str, message: str
) -> None:
    assert main(["list", shop, "--parent", key]) == 2
    said = capsys.readouterr()
    assert said.out == ""
    assert f"tadu list: --parent {message}" in said.err


def test_a_qualified_key_keeps_to_its_repository(
    shop: str, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    other = str(task_backlog(tmp_path / "docs", [sample_task(1), sample_task(11, parent=ONE)]))
    assert children(capsys, shop, other, "--parent", ONE) == [2, 3, 4, 11]
    assert children(capsys, shop, other, "--parent", f"docs:{ONE}") == [11]


def test_a_markdown_backlog_has_no_children(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n\n## Core\n\n- [ ] Fix it\n")
    assert children(capsys, str(tmp_path), "--parent", ONE) == []


def test_the_operation_passes_the_parent() -> None:
    line = operation_argv(OPERATIONS["list"], {"parent": ONE, "open": True}, Scope(("a",)))
    assert f"--parent={ONE}" in line
    assert "--open" in line
