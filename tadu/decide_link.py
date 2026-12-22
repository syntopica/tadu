"""The decision table of `tadu settle`: the first row that matches."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.provider_item import ProviderItem
from tadu.settle_row import SettleRow

if TYPE_CHECKING:
    from tadu.remote_task import RemoteTask
    from tadu.source_link import SourceLink


def decide_link(
    link: SourceLink, item: ProviderItem | str, tasks: tuple[RemoteTask, ...]
) -> SettleRow:
    """`item` is the failure's text when the provider failed; `tasks` are the link's, in order."""
    states = {task.state for task in tasks}
    # keys: one failed repository gives each of its tasks the same reason
    why = "; ".join(dict.fromkeys(task.reason for task in tasks if task.reason))
    failed = isinstance(item, str)
    state = "unknown" if isinstance(item, str) else item.state
    said = item if isinstance(item, str) else "the provider cannot tell the source's state"
    done = state == "completed"
    closed = states <= {"done", "cancelled"}
    moved = isinstance(item, ProviderItem) and item.revision != link.revision
    unclosed = "the source is completed, its tasks are not" + (f": {why}" if why else "")
    gone = "the provider does not have the source: `tadu release` it"
    decided = (
        "someone decided on the source since it was adopted: `tadu release` it, or "
        "`tadu adopt` it again with an open task"
    )
    cancelled = "a task was cancelled: close the source in its own system, or `tadu release` it"
    table = (
        (failed or state == "unknown", "provider_failed", True, said),
        (state == "missing", "missing", True, gone),
        (done and closed, "settled", False, ""),
        (done, "tasks_not_closed", True, unclosed),
        (moved, "held", True, decided),
        ("cancelled" in states, "cancelled", True, cancelled),
        ("unreadable" in states, "unreadable", True, why),
        (states != {"done"}, "waiting", False, ""),
        (True, "due", True, "every task is done"),
    )
    return next(SettleRow(code, person, detail) for hit, code, person, detail in table if hit)
