"""One line of `check list`."""

from __future__ import annotations


def check_line(check_id: str, check: dict[str, object]) -> str:
    """Id, status, topic/subject, the day it was done and the question."""
    line = f"{check_id} {check['status']} {check['topic']}/{check['subject']}"
    done = f" checked={check['checked']}" if "checked" in check else ""
    return f"{line}{done}: {check['question']}"
