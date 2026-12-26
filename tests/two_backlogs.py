"""Two repositories with a task backlog each, as `tadu move` needs."""

import json
from pathlib import Path

from sample_task import sample_task
from task_backlog import task_backlog


def two_backlogs(
    root: Path,
    tasks: list[dict[str, object]] | None = None,
    config: dict[str, object] | None = None,
) -> tuple[Path, Path]:
    """`api` holds the tasks (default: sample task 1), `shop` none; `config` is shop's."""
    held = [sample_task(1)] if tasks is None else tasks
    return task_backlog(root / "api", held), task_backlog(root / "shop", [], config)


def backlog_tasks(root: Path) -> dict[str, dict[str, object]]:
    """Each task by its folder and state of the file, such as `open/t-....json`."""
    todo = root / ".tadu"
    return {
        path.relative_to(todo).as_posix(): json.loads(path.read_text())
        for path in sorted(todo.glob("*/*.json"))
    }
