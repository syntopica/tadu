"""Findings about the archive folder as a whole."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.archive_moves import archive_moves
from tadu.archive_policy_problems import archive_policy_problems
from tadu.counted import counted
from tadu.finding import Finding
from tadu.relative_posix import relative_posix
from tadu.todo_layout import ARCHIVE_DIR, TODO_CONFIG

if TYPE_CHECKING:
    from datetime import date
    from pathlib import Path

    from tadu.task_file import TaskFile


def archive_findings(
    files: tuple[TaskFile, ...], todo: Path, config: dict[str, object], today: date
) -> tuple[Finding, ...]:
    """Archive layout and policy findings.

    A year that mixes YYYY/ and YYYY/MM/ folders, an archive without a policy, and the moves
    the policy calls for that were not made (a warning: closing tasks makes them due; none is
    planned for an invalid policy).
    """
    layouts: dict[str, set[int]] = {}
    for file in files:
        parts = relative_posix(file.path, todo).split("/")
        if parts[0] == ARCHIVE_DIR and len(parts) > 2:  # noqa: PLR2004 - archive/YYYY/<file>
            layouts.setdefault(parts[1], set()).add(len(parts))
    archive = str(todo / ARCHIVE_DIR)
    remedy = "run tadu archive --write"
    if config and "archive" not in config:
        remedy = "set an archive policy in tadu.json, then " + remedy
    findings = [
        Finding(
            "J006",
            "error",
            f"{archive}/{year}",
            0,
            f"mixes YYYY/ and YYYY/MM/ folders; {remedy}",
        )
        for year, depths in sorted(layouts.items())
        if len(depths) > 1
    ]
    # an empty config is one that could not be read: it says nothing about a policy
    if layouts and config and "archive" not in config:
        message = "archive/ holds tasks but tadu.json has no archive policy"
        findings.append(Finding("C003", "warning", archive, 0, message))
    policy = config.get("archive")
    if isinstance(policy, dict) and not archive_policy_problems(policy):
        due = len(archive_moves(files, todo, policy, today))
        message = (
            f"{counted(due, 'closed task')} due to move under the archive policy; "
            "run tadu archive --write"
        )
        findings += [Finding("C006", "warning", str(todo / TODO_CONFIG), 0, message)] if due else []
    return tuple(findings)
