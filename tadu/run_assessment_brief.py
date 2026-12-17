"""The assessment brief command."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.assessment_brief import assessment_brief
from tadu.has_uncommitted_record import has_uncommitted_record
from tadu.named_record import named_record
from tadu.repository_record_index import repository_record_index
from tadu.rested_on import rested_on

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_assessment_brief(args: argparse.Namespace, top: Path) -> int:
    """Print what a model needs to judge a record without seeing what the others said."""
    index = repository_record_index(top)
    record_id = str(named_record(index, args.record_id)[1]["id"])
    finding = index.findings.get(record_id)
    under = rested_on(finding[1]) if finding else ()
    if has_uncommitted_record(top, index, (record_id, *under)):
        print(
            "tadu assessment brief: the record or something under it is not committed, "
            "so git could not show later what was judged",
            file=sys.stderr,
        )
    print(assessment_brief(index, record_id, args.today))
    return 0
