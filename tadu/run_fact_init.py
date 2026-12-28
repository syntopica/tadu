"""The fact init command."""

from __future__ import annotations

import json
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.collection_placement_problems import collection_placement_problems
from tadu.create_file_exclusively import create_file_exclusively
from tadu.fact_checkout import fact_checkout
from tadu.fact_layout import FACT_MANIFEST
from tadu.fact_usage_error import FactUsageError
from tadu.find_fact_manifests import find_fact_manifests
from tadu.print_fact_saved import print_fact_saved

if TYPE_CHECKING:
    import argparse


def run_fact_init(args: argparse.Namespace) -> int:
    """Create an empty manifest, named after the directory; FactUsageError outside git."""
    directory = Path(args.dir)
    top = fact_checkout(directory).resolve()
    manifest = directory / FACT_MANIFEST
    if manifest.exists():
        msg = f"{manifest} already exists"
        raise FactUsageError(msg)
    held = find_fact_manifests(top)
    known = collection_placement_problems(top, held)
    placed = (*held, directory.resolve() / FACT_MANIFEST)
    for path, problem in collection_placement_problems(top, placed):
        if (path, problem) not in known:
            where = path.relative_to(top).as_posix()
            msg = f"{directory}: no collection can be there: {where} would be {problem}"
            raise FactUsageError(msg)
    empty = {
        "tadu": 2,
        "record": "fact",
        # path-name: the default name of a collection is the name of its folder
        "name": directory.resolve().name,
        "topics": {},
        "predicates": {},
    }
    if args.write:
        # writes: the new collection directory, then its manifest, created exclusively
        directory.mkdir(parents=True, exist_ok=True)
        create_file_exclusively(manifest, json.dumps(empty, indent=2) + "\n")
    print_fact_saved("init", manifest, write=args.write)
    return 0
