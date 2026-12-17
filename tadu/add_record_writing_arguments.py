"""Declare the options of `add` and `set` that findings and checks share."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse


def add_record_writing_arguments(
    name: str, add: argparse.ArgumentParser, change: argparse.ArgumentParser
) -> None:
    """The collection, the dry run, the common fields of a new record and the changes to one."""
    for parser in (add, change):
        parser.add_argument("--dir", default="facts", help="the collection (default: facts)")
        parser.add_argument("--write", action="store_true", help="write; without it a dry run")
    change.add_argument("record_id", metavar="ID", help=f"a {name} id or a unique prefix")
    change.add_argument(
        "changes",
        nargs="+",
        metavar="KEY=VALUE",
        help="key=value (a list: one text or a JSON array); key+= and key-= change one item of a list",
    )
    for key in ("topic", "subject"):
        add.add_argument(f"--{key}", required=True, help=f"the {name}'s {key}, a slug")
    add.add_argument(
        "--person", action="append", dest="persons", help="a declared person; repeat for more"
    )
    add.add_argument("--note", action="append", dest="notes", help="a line of context; repeat")
    add.add_argument(
        "--link", action="append", dest="links", help="a task, thread or document; repeat"
    )
    add.add_argument(
        "--by", "--as", required=True, dest="by", help="person id or agent:<name> who adds it"
    )
