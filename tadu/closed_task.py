"""Build the task a close writes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_task_refusal import closed_task_refusal
from tadu.decided_keys import decided_keys
from tadu.held_strings import held_strings
from tadu.refuse_close_options import refuse_close_options
from tadu.resolve_task_ids import resolve_task_ids
from tadu.task_command_error import TaskCommandError
from tadu.task_states import OPEN_TASK_STATES
from tadu.task_str import task_str

if TYPE_CHECKING:
    import argparse
    from datetime import date
    from pathlib import Path


def closed_task(
    task: dict[str, object], args: argparse.Namespace, day: date, todo: Path
) -> dict[str, object]:
    """The task with its closing keys appended; nothing it held is removed.

    --evidence closes it as done (result: --result, else the title), --decided closes a decision as
    done with the answer as its result, --resolution closes as cancelled, and --duplicate-of or
    --superseded-by as cancelled with that link and a resolution naming the task kept.
    """
    if task_str(task, "state") not in OPEN_TASK_STATES:
        raise TaskCommandError(closed_task_refusal(todo, task))
    refuse_close_options(args)
    closed = {**task, "closed": day.isoformat()}
    for link, said in (("duplicate_of", "Duplicate of"), ("superseded_by", "Superseded by")):
        if getattr(args, link):
            kept = resolve_task_ids(todo, [getattr(args, link)])[0]
            reason = args.resolution or f"{said} {kept}."
            return {**closed, "state": "cancelled", "resolution": reason, link: kept}
    if args.resolution:
        return {**closed, "state": "cancelled", "resolution": args.resolution}
    if args.decided:
        return {**closed, **decided_keys(task, args.decided, args.result)}
    result = args.result or task_str(task, "title")
    evidence = [*held_strings(task, "evidence"), args.evidence]
    return {**closed, "state": "done", "result": result, "evidence": evidence}
