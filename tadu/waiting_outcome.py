"""What a close means for one task that waited on the closed one."""

from __future__ import annotations

from tadu.task_str import task_str


def waiting_outcome(
    task: dict[str, object], closed: dict[str, object], still: list[str], short: dict[str, str]
) -> str:
    """The end of its report line. `still` holds the open tasks it waits on, `short` the short ids."""
    if closed.get("state") == "cancelled":
        kept = task_str(closed, "duplicate_of") or task_str(closed, "superseded_by")
        hint = f" (block on {short.get(kept, kept)} instead?)" if kept else ""
        return f" waited on this task, which is cancelled, not done: review it{hint}"
    if still:
        return f" still waits on {', '.join(short.get(target, target) for target in still)}"
    blocker = task_str(task, "blocker")
    if blocker:
        return f": no task blocks it any more, but it is still blocked by: {blocker}"
    own = task_str(task, "id") or ""
    how = f"; if it can start, run tadu set {short.get(own, own)} state=pending --write"
    return ": nothing blocks it now" + (how if task.get("state") == "blocked" else "")
