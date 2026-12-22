"""Read one task file."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.parse_task_text import parse_task_text
from tadu.read_text_exact import read_text_exact

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.task_file import TaskFile


def read_task_file(path: Path) -> TaskFile:
    """The task of the file; TaskFileError as parse_task_text raises it."""
    return parse_task_text(path, read_text_exact(path))
