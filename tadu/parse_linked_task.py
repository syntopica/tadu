"""Read one entry of a link's `tasks`."""

from __future__ import annotations

from tadu.linked_task import LinkedTask
from tadu.source_link_error import SourceLinkError
from tadu.source_mark_pattern import SOURCE_MARK_PATTERN
from tadu.task_id_pattern import TASK_ID_PATTERN


def parse_linked_task(entry: object) -> LinkedTask:
    """SourceLinkError unless it has exactly a repository key, a full task id and a mark."""
    if isinstance(entry, dict) and set(entry) == {"repository", "task", "mark"}:
        repository, task, mark = entry["repository"], entry["task"], entry["mark"]
        if (
            isinstance(repository, str)
            and repository
            and isinstance(task, str)
            and TASK_ID_PATTERN.fullmatch(task)
            and isinstance(mark, str)
            and SOURCE_MARK_PATTERN.fullmatch(mark)
        ):
            return LinkedTask(repository, task, mark)
    msg = "a task needs exactly a repository, a full task id and a urn:uuid: mark"
    raise SourceLinkError(msg)
