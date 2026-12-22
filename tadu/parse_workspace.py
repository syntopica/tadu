"""Build a workspace from the parsed shared file."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_top_level_keys import check_top_level_keys
from tadu.parse_organization import parse_organization
from tadu.parse_person import parse_person
from tadu.parse_project import parse_project
from tadu.parse_repository import parse_repository
from tadu.parse_view import parse_view
from tadu.table_rows import table_rows
from tadu.workspace import Workspace
from tadu.workspace_error import WorkspaceError
from tadu.workspace_file_names import WORKSPACE_FILE
from tadu.workspace_keys import WORKSPACE_KEYS
from tadu.workspace_problems import workspace_problems

if TYPE_CHECKING:
    from pathlib import Path


def parse_workspace(directory: Path, data: dict[str, object]) -> Workspace:
    """The workspace of `directory`; cross-reference problems come back in one error."""
    path = directory / WORKSPACE_FILE
    version = data.get("version")
    if isinstance(version, bool) or version != 1:
        msg = f"{path}: version must be 1"
        raise WorkspaceError(msg)
    check_top_level_keys(data, WORKSPACE_KEYS, path)
    workspace = Workspace(
        directory,
        tuple(parse_repository(r) for r in table_rows(data, "repository")),
        tuple(parse_project(r) for r in table_rows(data, "project")),
        tuple(parse_organization(r) for r in table_rows(data, "organization")),
        tuple(parse_person(r) for r in table_rows(data, "person")),
        tuple(parse_view(r) for r in table_rows(data, "view")),
    )
    problems = workspace_problems(workspace)
    if problems:
        raise WorkspaceError("; ".join(problems))
    return workspace
