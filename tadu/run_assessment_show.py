"""The assessment show command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assess_record import assess_record
from tadu.assessed_line import assessed_line
from tadu.assessed_record_id import assessed_record_id
from tadu.assessment_line import assessment_line
from tadu.collection_assessments import collection_assessments
from tadu.named_record import named_record
from tadu.print_record_lines import print_record_lines
from tadu.repository_record_index import repository_record_index

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_assessment_show(args: argparse.Namespace, top: Path) -> int:
    """Print a record's heading and every opinion of it, oldest first, with its settlements."""
    index = repository_record_index(top)
    found = named_record(index, assessed_record_id(index, args.record_id))
    opinions = collection_assessments(found[0]).get(str(found[1]["id"]), [])
    record = assess_record(index, found, opinions, args.today)
    print(assessed_line(record))
    for view in record.views:
        print(f"{view.data['id']} {assessment_line(view)}")
        print_record_lines(view.data, ("reason", "looked_at", "created_by"))
        entries = view.data.get("settlement")
        for entry in entries if isinstance(entries, list) else ():
            print(f"settlement: {entry['as']} {entry['on']} {entry['by']}: {entry['reason']}")
    return 0
