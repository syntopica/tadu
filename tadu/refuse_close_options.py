"""Refuse the close options that would say nothing or be dropped."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.task_command_error import TaskCommandError

if TYPE_CHECKING:
    import argparse

CANCELLING = ("resolution", "duplicate_of", "superseded_by")


def refuse_close_options(args: argparse.Namespace) -> None:
    """TaskCommandError for a blank option, or a result given to a task being cancelled."""
    for option in ("evidence", "decided", "result", *CANCELLING):
        given = getattr(args, option)
        if given is not None and not given.strip():
            msg = f"--{option.replace('_', '-')} must not be blank"
            raise TaskCommandError(msg)
    if args.result and any(getattr(args, option) for option in CANCELLING):
        msg = "a cancelled task has no result: leave --result out, or say it in --resolution"
        raise TaskCommandError(msg)
