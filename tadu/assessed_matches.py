"""Whether a record passes the filters of `assessment list`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_persons import fact_persons
from tadu.looked_at_by import looked_at_by
from tadu.record_kind_name import record_kind_name

if TYPE_CHECKING:
    import argparse

    from tadu.assessed_record import AssessedRecord


def assessed_matches(args: argparse.Namespace, record: AssessedRecord) -> bool:
    """The kind, topic, subject and person asked for, and no real look by `--without`."""
    data, kind = record.data, record_kind_name(record.id)
    named = data.get("persons")
    persons = (
        fact_persons(record.collection, data)
        if kind == "fact"
        else named
        if isinstance(named, list)
        else ()
    )
    return (
        args.kind in (None, kind)
        and args.topic in (None, data.get("topic"))
        and args.subject in (None, data.get("subject"))
        and (args.person is None or args.person in persons)
        and (args.without is None or not looked_at_by(record, args.without, args.since))
    )
