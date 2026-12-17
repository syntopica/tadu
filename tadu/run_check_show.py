"""The check show command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.check_line import check_line
from tadu.check_record_kind import CHECK_KIND
from tadu.named_record_id import named_record_id
from tadu.print_record_lines import print_record_lines
from tadu.print_resting_findings import print_resting_findings
from tadu.repository_record_index import repository_record_index

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_check_show(args: argparse.Namespace, top: Path) -> int:
    """Print a check and the findings that rest on it. `how` is shown, never run."""
    index = repository_record_index(top)
    check_id = named_record_id(index.checks, CHECK_KIND, args.record_id)
    check = index.checks[check_id][1]
    print(check_line(check_id, check))
    print_record_lines(
        check, ("persons", "how", "result", "evidence", "notes", "links", "created_by")
    )
    print_resting_findings(index, check_id, args.today)
    return 0
