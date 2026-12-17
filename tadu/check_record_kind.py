"""The check: a question, how to repeat it, and what came out."""

from __future__ import annotations

from tadu.record_kind import RecordKind

CHECK_KIND = RecordKind(
    name="check",
    folder="checks",
    prefix="c-",
    keys=(
        "tadu",
        "id",
        "record",
        "subject",
        "topic",
        "persons",
        "question",
        "how",
        "status",
        "result",
        "checked",
        "evidence",
        "notes",
        "links",
        "created",
        "created_by",
    ),
    required=(
        "tadu",
        "id",
        "record",
        "subject",
        "topic",
        "question",
        "how",
        "status",
        "created",
        "created_by",
    ),
    lists=("persons", "how", "result", "evidence", "notes", "links"),
    filled=("how",),
    lines=("question", "created_by"),
    dates=("checked", "created"),
    choices={"status": ("answered", "not-found", "unanswered", "pending")},
    managed=("tadu", "id", "record", "created", "created_by"),
)
