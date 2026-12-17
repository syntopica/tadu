"""Declare `tadu assessment` and its subcommands."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

from tadu.add_record_reading_arguments import add_record_reading_arguments
from tadu.assessment_groups import ASSESSMENT_GROUPS
from tadu.intermixed_parser import IntermixedParser
from tadu.non_negative_int import non_negative_int

if TYPE_CHECKING:
    import argparse


def add_assessment_parser(commands: argparse._SubParsersAction[IntermixedParser]) -> None:
    """Add `assessment` with `brief`, `add`, `settle`, `list` and `show`. None calls a model."""
    assessment = commands.add_parser(
        "assessment", help="what each model thinks of a fact, finding or check"
    )
    assessment.mixing = True
    sub = assessment.add_subparsers(
        dest="record_command", required=True, parser_class=IntermixedParser
    )
    brief = sub.add_parser("brief", help="print what a model needs to judge a record")
    add = sub.add_parser("add", help="record an opinion from the filled form of a brief")
    settle = sub.add_parser("settle", help="close or reopen an objection, or set an opinion aside")
    listing = sub.add_parser("list", help="list what needs another look, worst first")
    show = sub.add_parser("show", help="show every opinion of one record and its settlements")
    add_record_reading_arguments("fact, finding, check or assessment", listing, show)
    brief.add_argument("--dir", default=".", help="any directory of the checkout (default: .)")
    brief.add_argument("record_id", metavar="ID", help="a fact, finding or check id or prefix")
    for parser in (add, settle):
        parser.add_argument("--dir", default="facts", help="the collection (default: facts)")
        parser.add_argument("--write", action="store_true", help="write; without it a dry run")
        parser.add_argument("--by", required=True, help="person id or agent:<name> who records it")
    add.add_argument("--answer", required=True, metavar="FILE", help="the form; - reads stdin")
    add.add_argument("--model", help="<maker>/<model>, in place of the one in the form")
    add.add_argument("--new-maker", action="store_true", help="the collection's first by its maker")
    add.add_argument(
        "--outdated", action="store_true", help="keep an opinion of a text that changed since"
    )
    settle.add_argument("record_id", metavar="ID", help="an assessment id or a unique prefix")
    settle.add_argument(
        "--as", required=True, dest="meaning", choices=("fixed", "stands", "invalid", "reopened")
    )
    settle.add_argument("--reason", required=True, help="why, in one line")
    listing.add_argument(
        "--group",
        action="append",
        dest="groups",
        choices=ASSESSMENT_GROUPS,
        help="only this group; repeat for more",
    )
    listing.add_argument("--kind", choices=("fact", "finding", "check"), help="only this kind")
    listing.add_argument("--without", metavar="MODEL", help="no real look by this model or maker")
    listing.add_argument(
        "--since", type=date.fromisoformat, metavar="DATE", help="with --without: ignore older ones"
    )
    listing.add_argument("--limit", type=non_negative_int, default=20, help="0 prints all")
    listing.add_argument("--offset", type=non_negative_int, default=0, help="records to skip")
    listing.add_argument("--all", action="store_true", help="the agreed ones too")
