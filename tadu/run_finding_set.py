"""The finding set command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.change_record import change_record
from tadu.collection_record_index import collection_record_index
from tadu.finding_record_kind import FINDING_KIND
from tadu.print_fact_saved import print_fact_saved
from tadu.record_reference import record_reference
from tadu.record_target import record_target
from tadu.save_record import save_record
from tadu.stamp_seen import stamp_seen

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_finding_set(args: argparse.Namespace, collection: FactCollection) -> int:
    """Change a finding. An id added is stamped; the others keep what was seen at the last review."""
    index = collection_record_index(collection)
    finding, before = record_target(collection, FINDING_KIND, args.record_id)
    changed = change_record(
        finding,
        FINDING_KIND,
        args.changes,
        lambda key, text: record_reference(index, collection, key, text),
    )
    seen = finding.get("seen")
    stamped = stamp_seen(changed, index, seen if isinstance(seen, dict) else {})
    path = save_record(collection, stamped, before=before, write=args.write)
    print_fact_saved("set", path, write=args.write, group="finding")
    return 0
