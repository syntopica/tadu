"""The fact show command."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.build_record_index import build_record_index
from tadu.fact_citing_documents import fact_citing_documents
from tadu.fact_line import fact_line
from tadu.fact_persons import fact_persons
from tadu.fact_status import fact_status
from tadu.is_frozen_document import is_frozen_document
from tadu.named_fact_id import named_fact_id
from tadu.print_resting_findings import print_resting_findings
from tadu.repository_fact_index import repository_fact_index

if TYPE_CHECKING:
    import argparse
    from pathlib import Path


def run_fact_show(args: argparse.Namespace, top: Path) -> int:
    """Print a fact, its statement, its chain, persons and findings, and the lines that cite it."""
    index = repository_fact_index(top)
    fact_id = named_fact_id(index, args.fact_id)
    collection, fact = index.facts[fact_id]
    print(fact_line(fact_id, fact_status(index, fact_id, args.today), fact))
    print(f"title: {fact.get('title')}")
    statement = fact.get("statement")
    for line in statement if isinstance(statement, list) else ():
        print(f"statement: {line}")
    for successor in index.successors.get(fact_id, ()):
        print(f"successor: {successor}")
    if fact.get("supersedes"):
        print(f"predecessor: {fact['supersedes']}")
    if persons := fact_persons(collection, fact):
        print(f"persons: {', '.join(persons)}")
    print_resting_findings(build_record_index(index), fact_id, args.today)
    for path, line in fact_citing_documents(index, top, fact_id):
        frozen = " (frozen)" if is_frozen_document(top / path) else ""
        print(f"cited by: {path}:{line}{frozen}")
    return 0
