"""The finding list command."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.finding_line import finding_line
from tadu.finding_status import finding_status
from tadu.record_matches import record_matches
from tadu.repository_record_index import repository_record_index

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_finding_list(args: argparse.Namespace, top: Path) -> int:
    """Print the findings held or to review, by topic and subject.

    `--review` leaves only those to review; `--all` adds the corrected ones. `--json` prints the
    stored objects plus `status`.
    """
    index = repository_record_index(top)
    wanted = {"review"} if args.review else {"held", "review"}
    wanted |= {"corrected"} if args.all else set()
    rows = [
        (finding_id, finding_status(index, finding_id, args.today), finding)
        for finding_id, (owner, finding) in index.findings.items()
        if record_matches(args, owner, finding)
    ]
    rows = sorted(
        (r for r in rows if r[1] in wanted), key=lambda r: (r[2]["topic"], r[2]["subject"], r[0])
    )
    if args.json:
        print(json.dumps([{**f, "status": s} for _, s, f in rows], indent=2, ensure_ascii=False))
        return 0
    for row in rows:
        print(finding_line(*row))
    return 0
