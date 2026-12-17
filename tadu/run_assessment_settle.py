"""The assessment settle command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.collection_record_index import collection_record_index
from tadu.fact_person_by import fact_person_by
from tadu.fact_write_error import FactWriteError
from tadu.has_verified_copy import has_verified_copy
from tadu.print_fact_saved import print_fact_saved
from tadu.record_fingerprint import record_fingerprint
from tadu.record_problems import record_problems
from tadu.record_target import record_target
from tadu.save_record import save_record
from tadu.settlement_refusal import settlement_refusal
from tadu.view_assessment import view_assessment

if TYPE_CHECKING:
    import argparse

    from tadu.fact_collection import FactCollection


def run_assessment_settle(args: argparse.Namespace, collection: FactCollection) -> int:
    """Add what became of an opinion; only a person settles an objection to a verified fact."""
    assessment, before = record_target(collection, ASSESSMENT_KIND, args.record_id)
    broken, _ = record_problems(assessment, ASSESSMENT_KIND, collection)
    if broken:
        raise FactWriteError(broken)
    index = collection_record_index(collection)
    target = str(assessment["of"])
    view = view_assessment(index, assessment, record_fingerprint(index, target))
    refusal = settlement_refusal(view, args.meaning, corrected=target in index.corrected)
    if refusal:
        raise FactWriteError((refusal,))
    objects = assessment["verdict"] in ("doubt", "disagree")
    if args.meaning != "reopened" and objects and has_verified_copy(collection, target):
        args.by = fact_person_by(args.by)
    entry = {
        "as": args.meaning,
        "reason": args.reason,
        "by": args.by,
        "on": args.today.isoformat(),
    }
    entries = assessment.get("settlement")
    settled = {
        **assessment,
        "settlement": [*(entries if isinstance(entries, list) else ()), entry],
    }
    path = save_record(collection, settled, before=before, write=args.write)
    print_fact_saved("settle", path, write=args.write, group="assessment")
    return 0
