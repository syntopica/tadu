"""Declare `tadu finding` and its subcommands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.add_record_reading_arguments import add_record_reading_arguments
from tadu.add_record_writing_arguments import add_record_writing_arguments
from tadu.finding_record_kind import FINDING_KIND
from tadu.intermixed_parser import IntermixedParser

if TYPE_CHECKING:
    import argparse


def add_finding_parser(commands: argparse._SubParsersAction[IntermixedParser]) -> None:
    """Add `finding` with `add`, `set`, `review`, `list` and `show`."""
    finding = commands.add_parser("finding", help="conclusions and the facts they rest on")
    finding.mixing = True
    sub = finding.add_subparsers(
        dest="record_command", required=True, parser_class=IntermixedParser
    )
    add = sub.add_parser("add", help="record a conclusion and the facts it rests on")
    change = sub.add_parser("set", help="change keys of a finding")
    review = sub.add_parser("review", help="show what changed under a finding; it still holds")
    listing = sub.add_parser("list", help="list the findings, those to review included")
    show = sub.add_parser("show", help="show a finding and the state of all it rests on")
    add_record_writing_arguments("finding", add, change)
    add_record_reading_arguments("finding", listing, show)
    add.add_argument(
        "--statement", action="append", required=True, help="a line of the conclusion; repeat"
    )
    add.add_argument("--strength", required=True, choices=FINDING_KIND.choices["strength"])
    add.add_argument("--favours", help="a declared person, or neutral")
    for key in ("fact", "check"):
        add.add_argument(
            f"--{key}", action="append", default=[], dest=f"{key}s", help=f"a {key} it rests on"
        )
    add.add_argument("--missing", action="append", help="what would settle it; repeat for more")
    add.add_argument("--corrects", help="the finding this one replaces")
    add.add_argument("--correction", help="what the earlier conclusion said and why it was wrong")
    review.add_argument("record_id", metavar="ID", help="a finding id or a unique prefix")
    review.add_argument("--dir", default="facts", help="the collection (default: facts)")
    review.add_argument("--write", action="store_true", help="write; without it a dry run")
    review.add_argument("--by", "--as", required=True, dest="by", help="who reviewed it")
    listing.add_argument("--review", action="store_true", help="only those to review")
    listing.add_argument("--all", action="store_true", help="the corrected ones too")
