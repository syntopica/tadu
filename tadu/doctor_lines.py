"""The lines `tadu doctor` prints for its findings."""

from __future__ import annotations

from pathlib import PurePath

from tadu.finding import Finding
from tadu.format_finding import format_finding
from tadu.todo_layout import OPEN_DIR, TODO_DIRS

# one undeclared slug warns once per task that has it: one line in tadu.json settles them all
GROUPED = ("J008", "J009")


def doctor_lines(findings: list[Finding], *, as_json: bool) -> list[str]:
    """One line per finding, but in text one per undeclared category or type of a backlog.

    That line names the first open task that has it, else the first one, and counts the rest.
    """
    if as_json:
        return [format_finding(finding, as_json=True) for finding in findings]
    groups: dict[object, list[Finding]] = {}
    for index, finding in enumerate(findings):
        parts = PurePath(finding.path).parts
        folders = [at for at, part in enumerate(parts) if part in TODO_DIRS]
        grouped = finding.code in GROUPED and folders
        key = (finding.code, finding.message, parts[: folders[-1]]) if grouped else index
        groups.setdefault(key, []).append(finding)
    lines = []
    for group in groups.values():
        shown = group[0]
        if len(group) > 1:
            still = [one for one in group if OPEN_DIR in PurePath(one.path).parts[-2:-1]]
            shown = (still or group)[0]
            message = f"{shown.message} ({len(group)} tasks, {len(still)} open)"
            shown = Finding(shown.code, shown.severity, shown.path, shown.line, message)
        lines.append(format_finding(shown, as_json=False))
    return lines
