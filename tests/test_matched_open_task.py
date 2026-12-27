from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.matched_open_task import matched_open_task
from tadu.task_command_error import TaskCommandError


def test_the_one_open_title_with_the_text(tmp_path: Path) -> None:
    tasks = [sample_task(1, title="Fix login"), sample_task(2, title="Fix logout")]
    todo = (
        task_backlog(tmp_path, [*tasks, sample_task(3, "done", title="Fix login page")]) / ".tadu"
    )
    assert matched_open_task(todo, "login") == sample_id(1)
    with pytest.raises(TaskCommandError, match="2 open tasks match 'Fix': t-00000001 'Fix login'"):
        matched_open_task(todo, "Fix")
    with pytest.raises(TaskCommandError, match="0 open tasks match 'None'"):
        matched_open_task(todo, "None")
