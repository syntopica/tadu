"""The task `tadu adopt` writes, new or existing, with its mark."""

from __future__ import annotations

import argparse
import uuid
from typing import TYPE_CHECKING

from tadu.new_task import new_task
from tadu.short_task_id import short_task_id
from tadu.task_command_error import TaskCommandError
from tadu.task_problems import task_problems
from tadu.task_states import OPEN_TASK_STATES
from tadu.task_to_change import task_to_change

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.source_link import SourceLink
    from tadu.task_file import TaskFile


def adopted_task(
    args: argparse.Namespace, today: date, todo: Path, link: SourceLink | None
) -> tuple[dict[str, object], TaskFile | None, str]:
    """The task, the file it is in now and its mark: the link's, if the task still carries it."""
    old = None
    if args.task is None:
        task = new_task(args, today, todo)
    else:
        wanted = argparse.Namespace(id=args.task)
        old = task_to_change(todo, wanted, open_only=True)
        task = dict(old.task)
        if task.get("state") not in OPEN_TASK_STATES or task_problems(task):
            msg = (
                f"{short_task_id(todo, old.path.stem)}: not an open and valid task; see tadu doctor"
            )
            raise TaskCommandError(msg)
    links = task.get("links")
    carried = links if isinstance(links, list) else []
    named = (args.repository, task["id"])
    held = {t.mark for t in (link.tasks if link else ()) if (t.repository, t.task) == named}
    mark = next((value for value in carried if value in held), None)
    if mark is None:
        mark = f"urn:uuid:{uuid.uuid4()}"
        task["links"] = [*carried, mark]
    return task, old, str(mark)
