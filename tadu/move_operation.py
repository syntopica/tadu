"""The operation that moves tasks to another repository's backlog."""

from __future__ import annotations

from tadu.operation import Operation
from tadu.param import Param

MOVE = Operation(
    "move",
    "move open tasks to another repository's backlog (format 2)",
    (
        Param(
            "ids",
            "words",
            "the ids of the tasks, or a unique prefix of each (10 characters or more)",
            required=True,
            positional=True,
        ),
        Param(
            "to",
            "text",
            "the repository that gets them: its root, or its key in the --workspace",
            required=True,
            metavar="REPOSITORY",
        ),
        Param(
            "label",
            "text",
            "a name for that repository, written in the closed tasks (default: none is written)",
            metavar="NAME",
        ),
        Param("category", "text", "category there (default: the task's own)", metavar="NAME"),
        Param("type", "text", "type there (default: the task's own)", metavar="NAME"),
        Param("milestone", "text", "milestone there (default: the task's own)", metavar="NAME"),
        Param(
            "drop_relations", "flag", "leave out there the relations to tasks that are not moved"
        ),
    ),
    access="write",
    describe="Move open tasks to the backlog of another repository of this server, together "
    "with the relations between them. Each gets a new id there, and its old file closes as "
    "cancelled and says where it went. `to` is the repository as `list` names it.",
    target="root",
)
