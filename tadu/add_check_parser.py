"""Declare `tadu check` and its subcommands."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.add_record_reading_arguments import add_record_reading_arguments
from tadu.add_record_writing_arguments import add_record_writing_arguments
from tadu.check_record_kind import CHECK_KIND
from tadu.intermixed_parser import IntermixedParser

if TYPE_CHECKING:
    import argparse


def add_check_parser(commands: argparse._SubParsersAction[IntermixedParser]) -> None:
    """Add `check` with `add`, `set`, `list` and `show`. No subcommand runs what `how` says."""
    check = commands.add_parser("check", help="what was looked for, how, and what came out")
    check.mixing = True
    sub = check.add_subparsers(dest="record_command", required=True, parser_class=IntermixedParser)
    add = sub.add_parser("add", help="record a check, one that found nothing included")
    change = sub.add_parser("set", help="change keys of a check, as after repeating it")
    listing = sub.add_parser("list", help="list the checks")
    show = sub.add_parser("show", help="show a check and the findings that rest on it")
    add_record_writing_arguments("check", add, change)
    add_record_reading_arguments("check", listing, show)
    statuses = CHECK_KIND.choices["status"]
    add.add_argument("--question", required=True, help="what was asked, in one line")
    add.add_argument(
        "--how", action="append", required=True, help="how to repeat it; shown, never run; repeat"
    )
    add.add_argument("--status", required=True, choices=statuses)
    add.add_argument("--result", action="append", help="a line of what came out; repeat for more")
    add.add_argument("--checked", help="the day it was done (default today, unless pending)")
    add.add_argument("--evidence", action="append", help="<root>:<path>, a file or folder; repeat")
    listing.add_argument("--status", choices=statuses, help="only this status")
