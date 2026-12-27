"""The mark operation, for both backlog formats."""

from __future__ import annotations

from tadu.kinds import KINDS
from tadu.mark_states import MARK_STATES
from tadu.operation import Operation
from tadu.param import Param
from tadu.queues import QUEUES
from tadu.shared_params import ITEM_ID, ITEM_MATCH
from tadu.task_priorities import TASK_PRIORITIES

MARK_OPERATION = Operation(
    "mark",
    "set one open item's state or fields: blocked with the blocker named (such as a "
    "decision added for a person), pending again once unblocked, or in_progress",
    (
        ITEM_ID,
        ITEM_MATCH,
        Param("state", "choice", "new state", tuple(MARK_STATES)),
        Param("kind", "choice", "set the kind (TODO.md: Kind:)", KINDS),
        Param(
            "priority",
            "choice",
            "set the priority; untriaged is for tasks (format 2)",
            TASK_PRIORITIES,
        ),
        Param(
            "assignees",
            "list",
            "set the assignees: person ids; repeat or comma-separate",
            flags=("--assignee", "--assignees"),
            metavar="PERSON",
        ),
        Param("due", "text", "set the deadline, YYYY-MM-DD", metavar="YYYY-MM-DD"),
        Param(
            "check_on",
            "text",
            "set the day to look at it again, YYYY-MM-DD",
            metavar="YYYY-MM-DD",
        ),
        Param(
            "defer_until",
            "text",
            "set the day before which it cannot start, YYYY-MM-DD (TODO.md: Not before:)",
            flags=("--defer-until", "--not-before"),
            metavar="YYYY-MM-DD",
        ),
        Param(
            "labels",
            "list",
            "set the labels; repeat or comma-separate",
            flags=("--label", "--labels"),
            metavar="LABEL",
        ),
        Param("queue", "choice", "set the queue: backlog or ready", QUEUES),
        Param("estimate", "count", "set the estimate, in minutes", metavar="MINUTES"),
        Param("note", "text", "a paragraph added to the item; required for blocked"),
    ),
    access="write",
    describe="Set one open item's state: `blocked` with a note naming the blocker (for a "
    "task under .tadu/ that waits on another item, `set` its `blocked_by` instead), `pending` once it is unblocked, or `in_progress`. Also sets or "
    "changes its fields, such as priority or assignees, without editing the files.",
)
