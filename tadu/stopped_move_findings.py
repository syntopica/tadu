"""W005 findings for tasks a stopped move left open in one backlog and copied in another."""

from __future__ import annotations

from pathlib import Path

from tadu.finding import Finding
from tadu.short_task_id import short_task_id
from tadu.stable_task_id import stable_task_id
from tadu.task_folder_files import task_folder_files
from tadu.todo_folder import todo_folder
from tadu.todo_layout import CLOSED_DIR, OPEN_DIR, TASK_SUFFIX


def stopped_move_findings(paths: tuple[str, ...]) -> list[Finding]:
    """One warning per open task whose copy, by the id a move gives it, is in another root.

    Told from the backlogs alone, so every machine says the same. Only file names are read. A
    task that also has its closed file is left to J007.
    """
    # keys: the resolved folder, so a root given twice counts once
    todos = {todo_folder(Path(raw)).resolve(): raw for raw in paths}
    if len(todos) == 1:
        return []
    # keys: a task id; W002 reports one that is in two of the roots
    copies = {
        # path-name: a task file is named after its id
        path.stem: (path, raw)
        for todo, raw in todos.items()
        for path in task_folder_files(todo, "t-*")
    }
    findings: list[Finding] = []
    for todo, raw in todos.items():
        for path in sorted((todo / OPEN_DIR).glob(f"t-*{TASK_SUFFIX}")):
            # path-name: a task file is named after its id
            task_id = path.stem
            copy, to = copies.get(stable_task_id("move", task_id), (None, raw))
            # path-name: the closed file of a task has the name of its open one
            if to == raw or (todo / CLOSED_DIR / path.name).exists():
                continue
            message = (
                f"a move that stopped halfway left a copy of this open task in {copy}: run "
                f"tadu move {short_task_id(todo, task_id)} --root {raw} --to {to} again, with "
                "the options it had, to finish it"
            )
            findings.append(Finding("W005", "warning", str(path), 0, message))
    return findings
