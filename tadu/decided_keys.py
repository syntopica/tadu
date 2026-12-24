"""The closing keys of a decision somebody made."""

from __future__ import annotations

from tadu.held_strings import held_strings
from tadu.task_command_error import TaskCommandError


def decided_keys(task: dict[str, object], answer: str, result: str | None) -> dict[str, object]:
    """Done, with the answer as its result; TaskCommandError when the task is no decision."""
    if task.get("kind") != "decision":
        kind = task.get("kind", "none")
        msg = f"--decided is for a decision, and this task has kind {kind}: give --evidence"
        raise TaskCommandError(msg)
    if result:
        msg = "--decided is the result already: leave --result out"
        raise TaskCommandError(msg)
    evidence = [*held_strings(task, "evidence"), "Decided; the answer is the result."]
    return {"state": "done", "result": answer, "evidence": evidence}
