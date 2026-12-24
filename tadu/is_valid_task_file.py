"""Tell a task file whose fields can be trusted."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.finding import Finding
    from tadu.task_file import TaskFile


def is_valid_task_file(file: TaskFile, own: tuple[Finding, ...]) -> bool:
    """True when this tool may rewrite the file and `own`, the findings about it, has no J003."""
    return file.writable and not any(finding.code == "J003" for finding in own)
