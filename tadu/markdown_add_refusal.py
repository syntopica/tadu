"""Why `tadu add` cannot honour an option on a TODO.md backlog."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_id_pattern import TASK_ID_PATTERN

if TYPE_CHECKING:
    import argparse


def markdown_add_refusal(args: argparse.Namespace) -> str | None:
    """The reason, or None: every option given must land in the item, never be dropped.

    The options only a task backlog has are refused by format_refusal. --blocked-by
    becomes a `Depends on:` paragraph, which needs whole task ids.
    """
    partial = [key for key in args.blocked_by or () if not TASK_ID_PATTERN.match(key)]
    if partial:
        return f"--blocked-by {partial[0]}: give the whole task id in a TODO.md backlog"
    return None
