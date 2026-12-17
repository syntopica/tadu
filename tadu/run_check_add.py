"""The check add command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_record_kind import CHECK_KIND
from tadu.checked_evidence import checked_evidence
from tadu.new_record import new_record
from tadu.print_fact_saved import print_fact_saved
from tadu.save_record import save_record

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_check_add(args: argparse.Namespace, collection: FactCollection) -> int:
    """Record a check; one that is not pending was done today unless `--checked` says otherwise."""
    if args.checked is None and args.status != "pending":
        args.checked = args.today.isoformat()
    check = checked_evidence(collection, new_record(args, CHECK_KIND), None)
    path = save_record(collection, check, before=None, write=args.write)
    print_fact_saved("add", path, write=args.write, group="check")
    return 0
