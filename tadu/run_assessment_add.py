"""The assessment add command."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.check_new_assessment import check_new_assessment
from tadu.collection_record_index import collection_record_index
from tadu.fact_write_error import FactWriteError
from tadu.new_record import new_record
from tadu.print_fact_saved import print_fact_saved
from tadu.read_assessment_answer import read_assessment_answer
from tadu.record_problems import record_problems
from tadu.save_record import save_record

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def run_assessment_add(args: argparse.Namespace, collection: FactCollection) -> int:
    """Record the opinion in a filled form; other opinions of the record are not shown."""
    answer = read_assessment_answer(args.answer)
    answer["model"] = args.model or answer.get("model")
    answer["assessed"] = answer.get("assessed") or args.today.isoformat()
    form = argparse.Namespace(**answer, today=args.today, by=args.by)
    assessment = new_record(form, ASSESSMENT_KIND)
    broken, _ = record_problems(assessment, ASSESSMENT_KIND, collection)
    if broken:
        raise FactWriteError(broken)
    flags = {"outdated": args.outdated, "new-maker": args.new_maker}
    allowed = tuple(name for name, given in flags.items() if given)
    check_new_assessment(collection, collection_record_index(collection), assessment, allowed)
    path = save_record(collection, assessment, before=None, write=args.write)
    print_fact_saved("add", path, write=args.write, group="assessment")
    return 0
