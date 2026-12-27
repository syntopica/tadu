"""Decide whether git is halfway through a merge of the backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_output import git_output
from tadu.log_archive_layout import LOG_ARCHIVE_DIR
from tadu.todo_layout import ROOT_HISTORY_INDEX, TODO_DIRS
from tadu.v1_file_names import V1_FILES

if TYPE_CHECKING:
    from pathlib import Path


def unmerged_refusal(root: Path) -> str | None:
    """Why not: a file a migration reads has conflict markers, which would become text. Or None."""
    places = (*TODO_DIRS, *V1_FILES, ROOT_HISTORY_INDEX, "/".join(LOG_ARCHIVE_DIR))
    if git_output(root, "ls-files", "--unmerged", "--", *places):
        return "git has unmerged tasks; finish the merge first"
    return None
