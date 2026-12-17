"""The check list command."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.check_line import check_line
from tadu.record_matches import record_matches
from tadu.repository_record_index import repository_record_index

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_check_list(args: argparse.Namespace, top: Path) -> int:
    """Print the checks, by topic and subject; `--json` prints the stored objects."""
    index = repository_record_index(top)
    rows = sorted(
        (
            (check_id, check)
            for check_id, (owner, check) in index.checks.items()
            if record_matches(args, owner, check) and args.status in (None, check["status"])
        ),
        key=lambda r: (r[1]["topic"], r[1]["subject"], r[0]),
    )
    if args.json:
        print(json.dumps([check for _, check in rows], indent=2, ensure_ascii=False))
        return 0
    for row in rows:
        print(check_line(*row))
    return 0
