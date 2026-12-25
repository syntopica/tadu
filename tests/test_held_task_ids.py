"""A relation can lose a task that no longer exists, and never gains one."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.held_task_ids import held_task_ids
from tadu.task_command_error import TaskCommandError

GONE = sample_id(9)
GONE_TWIN = f"{GONE[:-1]}a"


def relation(root: Path) -> object:
    return json.loads((root / ".tadu" / "open" / f"{sample_id(1)}.json").read_text()).get("related")


@pytest.mark.parametrize("key", [GONE, GONE[:10]])
def test_set_removes_a_missing_task_from_a_relation(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], key: str
) -> None:
    held = [sample_id(2), GONE]
    root = task_backlog(tmp_path, [sample_task(1, related=held), sample_task(2)])
    argv = ["set", sample_id(1), "--root", str(root), "--write"]
    assert main([*argv, f"related+={GONE}"]) == 2
    assert f"{GONE}: no such task" in capsys.readouterr().err
    assert main([*argv, f"related-={key}"]) == 0
    assert relation(root) == [sample_id(2)]


def test_a_key_the_relation_does_not_hold_is_looked_up_in_the_backlog(tmp_path: Path) -> None:
    todo = task_backlog(tmp_path, [sample_task(1), sample_task(2)]) / ".tadu"
    assert held_task_ids(todo, ["t-00000002"], [GONE]) == [sample_id(2)]
    with pytest.raises(TaskCommandError, match="no such task"):
        held_task_ids(todo, [GONE], [sample_id(2)])


def test_a_prefix_of_two_held_ids_is_not_guessed(tmp_path: Path) -> None:
    todo = task_backlog(tmp_path, [sample_task(1)]) / ".tadu"
    assert held_task_ids(todo, [GONE_TWIN], [GONE, GONE_TWIN]) == [GONE_TWIN]
    with pytest.raises(TaskCommandError, match="no such task"):
        held_task_ids(todo, [GONE[:10]], [GONE, GONE_TWIN])
