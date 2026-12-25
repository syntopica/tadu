"""Checks for the active backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.closed_item_pattern import CLOSED_ITEM_PATTERN
from tadu.fenced_lines import fenced_lines
from tadu.finding import Finding
from tadu.has_state_legend import has_state_legend
from tadu.read_text_exact import read_text_exact
from tadu.todo_folder import todo_folder

if TYPE_CHECKING:
    from pathlib import Path


def check_todo_file(root: Path) -> tuple[Finding, ...]:
    """Report a missing backlog, a missing legend and closed items left active."""
    path = root / "TODO.md"
    if not path.is_file():
        # A .tadu/ without tadu.json is a task backlog whose `tadu init --format 2` stopped.
        hint = "; .tadu/ has no tadu.json: run tadu init --format 2 --write again"
        message = "no TODO.md" + (hint if todo_folder(root).is_dir() else "")
        return (Finding("T001", "error", str(path), 0, message),)
    text = read_text_exact(path)
    if not text.strip():
        return (Finding("T004", "error", str(path), 0, "TODO.md is empty"),)
    findings: list[Finding] = []
    if not has_state_legend(text):
        findings.append(Finding("T002", "warning", str(path), 1, "no state legend"))
    lines = text.splitlines()
    # an example in a code fence is text, as it is to every command
    for number, (line, fenced) in enumerate(zip(lines, fenced_lines(lines), strict=True), 1):
        if not fenced and CLOSED_ITEM_PATTERN.match(line):
            findings.append(
                Finding(
                    "T003",
                    "error",
                    str(path),
                    number,
                    "closed item in the active backlog; move it to TODO_LOG.md",
                )
            )
    return tuple(findings)
