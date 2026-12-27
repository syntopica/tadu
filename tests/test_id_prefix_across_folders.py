"""A short id names one task of the whole backlog, whichever tasks a command reads."""

from pathlib import Path

import pytest
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main

OPEN = "t-0000000a-1000-4000-8000-000000000001"
CLOSED = "t-0000000a-2000-4000-8000-000000000002"
CHILD = "t-0000000b-0000-4000-8000-000000000003"


@pytest.fixture
def repo(tmp_path: Path) -> str:
    tasks = [
        sample_task(1, id=OPEN, title="Open one"),
        sample_task(2, state="done", id=CLOSED, title="Closed one", closed="2025-01-01"),
        sample_task(3, id=CHILD, title="Child", parent=OPEN),
    ]
    return str(task_backlog(tmp_path / "shop", tasks))


@pytest.mark.parametrize(
    "command",
    [
        ["list"],
        ["list", "--open"],
        ["ready"],
        ["next"],
        ["prime"],
        ["similar", "Open one", "--open"],
    ],
)
def test_the_printed_id_is_accepted(
    repo: str, command: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    name, *rest = command
    assert main([name, *rest, repo] if name != "similar" else [name, rest[0], repo, "--open"]) == 0
    assert "t-0000000a-1 " in capsys.readouterr().out
    assert main(["show", "t-0000000a-1", repo]) == 0


def test_a_prefix_a_closed_task_shares_is_ambiguous(
    repo: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["show", "t-0000000a", repo]) == 1
    assert "matches several items: t-0000000a-1, t-0000000a-2;" in capsys.readouterr().err
    assert main(["show", "shop:t-0000000a", repo]) == 1
    assert main(["show", OPEN, repo]) == 0
    assert main(["list", "--parent", "t-0000000a", repo]) == 2
    assert main(["list", "--parent", "shop:t-0000000a-1", repo]) == 0


def test_a_closed_parent_without_children_is_known(
    repo: str, capsys: pytest.CaptureFixture[str]
) -> None:
    assert main(["list", "--parent", "t-0000000a-2", repo]) == 0
    assert capsys.readouterr().out == ""
