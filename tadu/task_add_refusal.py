"""Why `tadu add` cannot honour an option on a task backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse


def task_add_refusal(args: argparse.Namespace) -> str | None:
    """The reason, or None: --no-id has no meaning, as every task has an id."""
    if args.no_id:
        return "--no-id: every task of a task backlog has an id"
    return None
