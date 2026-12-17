"""The assessment list command."""

from __future__ import annotations

import json
import sys
from collections import Counter
from typing import TYPE_CHECKING

from tadu.assessed_json import assessed_json
from tadu.assessed_line import assessed_line
from tadu.assessed_matches import assessed_matches
from tadu.assessed_order import assessed_order
from tadu.assessed_records import assessed_records
from tadu.assessment_groups import ASSESSMENT_GROUPS
from tadu.assessment_line import assessment_line
from tadu.card_page import card_page
from tadu.fact_usage_error import FactUsageError
from tadu.repository_record_index import repository_record_index

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_assessment_list(args: argparse.Namespace, top: Path) -> int:
    """Print the size of each group, then the records, worst first, with the opinions that count."""
    if args.since is not None and args.without is None:
        msg = "--since needs --without: it ignores the looks of that model before a day"
        raise FactUsageError(msg)
    found = assessed_records(repository_record_index(top), args.dir, args.today)
    records = sorted((r for r in found if assessed_matches(args, r)), key=assessed_order)
    sizes = Counter(r.group for r in records)
    hidden = None if args.all or args.groups else "agreed"
    rows = [r for r in records if r.group != hidden and r.group in (args.groups or (r.group,))]
    shown, note = card_page(tuple(rows), args.offset, args.limit)
    if note:
        print(note, file=sys.stderr)
    if args.json:
        # keys: each group once
        counts = {g: sizes[g] for g in ASSESSMENT_GROUPS}
        out = {"groups": counts, "records": [assessed_json(r) for r in shown]}
        print(json.dumps(out, indent=2, ensure_ascii=False))
        return 0
    print(", ".join(f"{sizes[g]} {g}" for g in ASSESSMENT_GROUPS))
    for record in shown:
        print(assessed_line(record))
        for view in record.views:
            if view.state != "invalid" and (view.current or view.state == "open"):
                print(f"  {assessment_line(view)}")
    return 0
