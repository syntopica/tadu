"""Why a text cannot name a task."""

from __future__ import annotations

from tadu.short_keys import MIN_LENGTH


def task_key_problem(key: str) -> str | None:
    """The reason, or None for text that may be a task id or a prefix of one."""
    if ":t-" in key:
        return "give the id alone, and choose its repository with --repository"
    if key != key.lower() and key.lower().startswith("t-"):
        return f"task ids are lowercase: {key.lower()}"
    if key.startswith("k-"):
        return "a k- key names an item of a TODO.md backlog; give a task id"
    named = key.startswith("t-") and len(key) >= MIN_LENGTH
    return None if named else f"give a task id, or at least its first {MIN_LENGTH} characters"
