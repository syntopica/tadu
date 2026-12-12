"""Declare `tadu fact` and its subcommands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.add_fact_add_arguments import add_fact_add_arguments
from tadu.add_fact_source_arguments import add_fact_source_arguments
from tadu.fact_source_options import FACT_SOURCE_OPTIONS
from tadu.intermixed_parser import IntermixedParser

if TYPE_CHECKING:
    import argparse


def add_fact_parser(commands: argparse._SubParsersAction[IntermixedParser]) -> None:
    """Add `fact` with `init`, `add`, `source`, `set`, `check`, `verify`, `refute` and `drop`.

    `fact` itself parses plainly (`mixing`), since intermixed parsing refuses subparsers;
    each subcommand parses intermixed. Every one takes `--dir`; those that change files `--write`.
    """
    fact = commands.add_parser("fact", help="verified facts: collections, claims and their sources")
    fact.mixing = True
    sub = fact.add_subparsers(dest="fact_command", required=True, parser_class=IntermixedParser)
    init = sub.add_parser("init", help="create a collection's tadu-facts.json")
    add = sub.add_parser("add", help="claim a fact, showing similar facts first")
    source = sub.add_parser("source", help="add a source to a claimed fact")
    change = sub.add_parser("set", help="change keys of a claimed fact")
    check = sub.add_parser("check", help="run the hash and quote checks of a fact's sources")
    verify = sub.add_parser(
        "verify", help="seal a claimed fact after a person has read its sources"
    )
    refute = sub.add_parser("refute", help="close a claimed fact shown false")
    drop = sub.add_parser("drop", help="close a claimed fact that no longer matters")
    for parser in (init, add, source, change, check, verify, refute, drop):
        parser.add_argument("--dir", default="facts", help="the collection (default: facts)")
    for parser in (init, add, source, change, verify, refute, drop):
        parser.add_argument("--write", action="store_true", help="write; without it a dry run")
    add_fact_add_arguments(add)
    for parser in (source, change, check, verify, refute, drop):
        parser.add_argument("fact_id", metavar="ID", help="a fact id or a unique prefix")
    source.add_argument("source_kind", metavar="KIND", choices=tuple(FACT_SOURCE_OPTIONS))
    add_fact_source_arguments(source)
    for parser in (verify, refute, drop):
        parser.add_argument("--by", "--as", required=True, dest="by", help="the person who decides")
    for parser in (refute, drop):
        parser.add_argument("--resolution", required=True, help="why, in one line")
    change.add_argument("changes", nargs="+", metavar="KEY=VALUE", help="the keys to change")
