"""The finding add command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.collection_record_index import collection_record_index
from tadu.finding_record_kind import FINDING_KIND
from tadu.new_record import new_record
from tadu.print_fact_saved import print_fact_saved
from tadu.record_reference import record_reference
from tadu.save_record import save_record
from tadu.stamp_seen import stamp_seen

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_finding_add(args: argparse.Namespace, collection: FactCollection) -> int:
    """Record a conclusion and what each fact and check under it says today."""
    index = collection_record_index(collection)
    for key in ("facts", "checks"):
        setattr(
            args, key, [record_reference(index, collection, key, t) for t in getattr(args, key)]
        )
    if args.corrects:
        args.corrects = record_reference(index, collection, "corrects", args.corrects)
    finding = {
        **new_record(args, FINDING_KIND),
        "reviewed": args.today.isoformat(),
        "reviewed_by": args.by,
    }
    path = save_record(collection, stamp_seen(finding, index, {}), before=None, write=args.write)
    print_fact_saved("add", path, write=args.write, group="finding")
    return 0
