"""The fact command: run one subcommand of `tadu fact`."""

from __future__ import annotations

import contextlib
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.backlog_lock import backlog_lock
from tadu.fact_checkout import fact_checkout
from tadu.fact_collection_error import FactCollectionError
from tadu.fact_commands import FACT_COMMANDS
from tadu.fact_error_status import fact_error_status
from tadu.fact_scope import fact_scope
from tadu.fact_usage_error import FactUsageError
from tadu.fact_write_error import FactWriteError
from tadu.run_command import run_command
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_fact(args: argparse.Namespace, today: date) -> int:
    """Run `args.fact_command`; its exit status: 0, 1 when the format refuses, 2 on bad usage.

    A command that writes holds the collection's lock; `args.today` carries the day.
    """
    name = args.fact_command
    args.today = today
    try:
        if name == "init":
            return run_command(FACT_COMMANDS[name], args)
        if name in ("list", "show", "cite"):
            return run_command(FACT_COMMANDS[name], args, fact_checkout(Path(args.dir)))
        collection = fact_scope(args.dir)
        with (
            backlog_lock(collection.directory)
            if getattr(args, "write", False)
            else contextlib.nullcontext()
        ):
            return run_command(FACT_COMMANDS[name], args, collection)
    except (
        FactUsageError,
        FactCollectionError,
        FactWriteError,
        FileExistsError,
        UnreadableFileError,
    ) as error:
        return fact_error_status(name, error)
