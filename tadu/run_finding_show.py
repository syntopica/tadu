"""The finding show command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding_line import finding_line
from tadu.finding_record_kind import FINDING_KIND
from tadu.finding_status import finding_status
from tadu.finding_supports import finding_supports
from tadu.named_record_id import named_record_id
from tadu.print_record_lines import print_record_lines
from tadu.repository_record_index import repository_record_index
from tadu.support_line import support_line

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_finding_show(args: argparse.Namespace, top: Path) -> int:
    """Print a finding, the state of everything under it, and what it corrects or is corrected by."""
    index = repository_record_index(top)
    finding_id = named_record_id(index.findings, FINDING_KIND, args.record_id)
    finding = index.findings[finding_id][1]
    print(finding_line(finding_id, finding_status(index, finding_id, args.today), finding))
    print_record_lines(finding, ("persons", "statement"))
    for support in finding_supports(finding, index, args.today):
        print(f"rests on: {support_line(support, index)}")
    print_record_lines(
        finding,
        ("missing", "corrects", "correction", "notes", "links", "created_by", "reviewed_by"),
    )
    for other in index.corrected.get(finding_id, ()):
        print(f"corrected by: {other}")
    return 0
