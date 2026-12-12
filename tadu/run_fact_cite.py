"""The fact cite command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_fact_index import build_fact_index
from tadu.named_fact_id import named_fact_id
from tadu.repository_collections import repository_collections

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_fact_cite(args: argparse.Namespace, top: Path) -> int:
    """Print the citation marker of the fact an id or prefix names, with its full id."""
    index = build_fact_index(repository_collections(top))
    print(f"[[fact:{named_fact_id(index, args.fact_id)}]]")
    return 0
