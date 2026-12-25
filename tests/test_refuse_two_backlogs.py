from pathlib import Path

import pytest
from legacy_backlog import legacy_backlog
from sample_task import sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.refuse_two_backlogs import refuse_two_backlogs
from tadu.two_backlogs_error import TwoBacklogsError


def test_one_backlog_is_fine(tmp_path: Path) -> None:
    refuse_two_backlogs(legacy_backlog(tmp_path / "old", [sample_task(1)]))
    root = task_backlog(tmp_path / "new", [sample_task(1)])
    (root / "todo").mkdir()
    refuse_two_backlogs(root)


def test_tasks_in_both_folders(tmp_path: Path) -> None:
    root = task_backlog(legacy_backlog(tmp_path, [sample_task(1)]), [sample_task(2)])
    with pytest.raises(TwoBacklogsError, match=r"tasks in both \.tadu/ and todo/"):
        refuse_two_backlogs(root)


@pytest.mark.parametrize(
    "command", [["list"], ["doctor"], ["add", "--title", "Three", "--category", "core", "--write"]]
)
def test_every_command_stops_with_the_way_out(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], command: list[str]
) -> None:
    root = task_backlog(legacy_backlog(tmp_path, [sample_task(1)]), [sample_task(2)])
    code = main([command[0], str(root), *command[1:]])
    out, err = capsys.readouterr()
    assert code != 0
    assert "run tadu migrate --write to bring them together" in out + err
    assert len([*root.rglob("t-*.json")]) == 2
