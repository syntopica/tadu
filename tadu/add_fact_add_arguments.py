"""Add the options of `tadu fact add`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.add_fact_source_arguments import add_fact_source_arguments
from tadu.fact_source_options import FACT_SOURCE_OPTIONS

if TYPE_CHECKING:
    import argparse


def add_fact_add_arguments(parser: argparse.ArgumentParser) -> None:
    """The fields of a new claimed fact, who adds it, and at most one source."""
    for name in ("topic", "subject", "predicate", "title"):
        parser.add_argument(f"--{name}", required=True, help=f"the fact's {name}")
    parser.add_argument(
        "--value", required=True, help="the fact's value, of the predicate's type; money: 12.50 EUR"
    )
    parser.add_argument("--as-of", required=True, help="the date the sources state the value for")
    parser.add_argument(
        "--statement", action="append", required=True, help="a line of the claim; repeat for more"
    )
    parser.add_argument(
        "--by", "--as", required=True, dest="by", help="person id or agent:<name> who adds it"
    )
    parser.add_argument("--supersedes", help="the current verified fact this one replaces")
    parser.add_argument(
        "--source-kind", choices=tuple(FACT_SOURCE_OPTIONS), help="attach one source of this kind"
    )
    add_fact_source_arguments(parser)
