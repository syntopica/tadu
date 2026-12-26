"""What doctor will say about a task because of the change just made to it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_task_text import canonical_task_text
from tadu.checked_task_files import checked_task_files
from tadu.declared_vocabulary import declared_vocabulary
from tadu.is_valid_task_file import is_valid_task_file
from tadu.task_contradiction_findings import task_contradiction_findings
from tadu.task_file import TaskFile
from tadu.task_file_findings import task_file_findings
from tadu.task_location import task_location
from tadu.task_relation_findings import task_relation_findings
from tadu.task_relations import task_relations
from tadu.task_vocabulary_findings import task_vocabulary_findings
from tadu.todo_config_findings import todo_config_findings
from tadu.without_empty_values import without_empty_values

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.finding import Finding


def new_task_findings(
    todo: Path, old: TaskFile | None, task: dict[str, object], today: date
) -> tuple[Finding, ...]:
    """The findings about `task` that `old`, the file it was read from, did not have."""
    cleaned = without_empty_values(task)
    new = TaskFile(
        task_location(todo, cleaned), canonical_task_text(cleaned), cleaned, writable=True
    )
    config = todo_config_findings(todo)[1]
    declared = declared_vocabulary(config)
    by_id: dict[str, TaskFile] = {}
    if task_relations(cleaned):
        # keys: duplicate ids are reported by doctor
        by_id = {str(f.task.get("id")): f for f, _ in checked_task_files(todo) if f is not None}

    def findings(file: TaskFile) -> tuple[Finding, ...]:
        own = task_file_findings(file)
        if not is_valid_task_file(file, own):
            return own
        return (
            *own,
            *task_vocabulary_findings(file, config, declared, today),
            *task_contradiction_findings(file, todo, today),
            *task_relation_findings(file, by_id),
        )

    had = {(f.code, f.message) for f in findings(old)} if old else set()
    return tuple(f for f in findings(new) if (f.code, f.message) not in had)
