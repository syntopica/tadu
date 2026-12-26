"""Declare the command that moves a task to another repository."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse

    from tadu.intermixed_parser import IntermixedParser


def add_move_parser(commands: argparse._SubParsersAction[IntermixedParser]) -> None:
    """Add `move`. It works on two repositories, so it is no operation of one backlog."""
    move = commands.add_parser("move", help="move an open task to another repository's backlog")
    move.add_argument("id", metavar="ID", help="task id or unique prefix (10 characters or more)")
    move.add_argument(
        "--to", required=True, metavar="DIR", help="repository root that gets the task"
    )
    move.add_argument(
        "--root", default=".", metavar="DIR", help="repository root the task is in (default: .)"
    )
    move.add_argument(
        "--label",
        metavar="NAME",
        help="name of the other repository, written in the closed task (default: none is written)",
    )
    for key in ("category", "type", "milestone"):
        move.add_argument(f"--{key}", metavar="NAME", help=f"{key} there (default: the task's own)")
    move.add_argument("--write", action="store_true", help="write; without it a dry run")
