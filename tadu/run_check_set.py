"""The check set command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.change_record import change_record
from tadu.check_record_kind import CHECK_KIND
from tadu.checked_evidence import checked_evidence
from tadu.print_fact_saved import print_fact_saved
from tadu.record_target import record_target
from tadu.save_record import save_record

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_check_set(args: argparse.Namespace, collection: FactCollection) -> int:
    """Change a check, for example after repeating it."""
    check, before = record_target(collection, CHECK_KIND, args.record_id)
    changed = change_record(check, CHECK_KIND, args.changes, lambda _, text: text)
    checked_evidence(collection, changed, check.get("evidence"))
    path = save_record(collection, changed, before=before, write=args.write)
    print_fact_saved("set", path, write=args.write, group="check")
    return 0
