"""The finding review command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.collection_record_index import collection_record_index
from tadu.finding_record_kind import FINDING_KIND
from tadu.finding_supports import finding_supports
from tadu.print_fact_saved import print_fact_saved
from tadu.record_target import record_target
from tadu.review_finding import review_finding
from tadu.save_record import save_record
from tadu.stamp_seen import stamp_seen
from tadu.support_line import support_line

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_finding_review(args: argparse.Namespace, collection: FactCollection) -> int:
    """Show what changed under a finding, then record that its conclusion still holds."""
    index = collection_record_index(collection)
    finding, before = record_target(collection, FINDING_KIND, args.record_id)
    supports = finding_supports(finding, index, args.today)
    for support in supports:
        print(support_line(support, index))
    reviewed = {
        **review_finding(finding, supports),
        "reviewed": args.today.isoformat(),
        "reviewed_by": args.by,
    }
    stamped = stamp_seen(reviewed, index, {})
    path = save_record(collection, stamped, before=before, write=args.write)
    print_fact_saved("review", path, write=args.write, group="finding")
    return 0
