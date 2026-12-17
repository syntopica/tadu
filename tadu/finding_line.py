"""One line of `finding list`."""

from __future__ import annotations


def finding_line(finding_id: str, status: str, finding: dict[str, object]) -> str:
    """Id, status, topic/subject, strength, whom it favours, and the first line of the conclusion."""
    line = f"{finding_id} {status} {finding['topic']}/{finding['subject']} {finding['strength']}"
    if "favours" in finding:
        line += f" favours={finding['favours']}"
    statement = finding["statement"]
    return f"{line} reviewed={finding['reviewed']}: {statement[0] if isinstance(statement, list) else statement}"
