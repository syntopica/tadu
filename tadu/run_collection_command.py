"""Run one subcommand of `tadu fact`, `finding`, `check` or `assessment`."""

from __future__ import annotations

import contextlib
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.backlog_lock import backlog_lock
from tadu.fact_checkout import fact_checkout
from tadu.fact_collection_error import FactCollectionError
from tadu.fact_error_status import fact_error_status
from tadu.fact_scope import fact_scope
from tadu.fact_usage_error import FactUsageError
from tadu.fact_write_error import FactWriteError
from tadu.require_unlinked_collection import require_unlinked_collection
from tadu.run_command import run_command
from tadu.unreadable_file_error import UnreadableFileError

if TYPE_CHECKING:
    import argparse


def run_collection_command(args: argparse.Namespace, group: str, name: str, runner: str) -> int:
    """The exit status: 0, 1 when the format refuses, 2 on bad usage.

    `init` gets the arguments alone, a reading command the checkout and any other the
    collection, whose lock it holds while it writes.
    """
    try:
        if name == "init":
            return run_command(runner, args)
        if name in ("list", "show", "cite", "brief"):
            return run_command(runner, args, fact_checkout(Path(args.dir)))
        collection = fact_scope(args.dir)
        if "write" in args:
            require_unlinked_collection(collection)
        with (
            backlog_lock(collection.directory)
            if getattr(args, "write", False)
            else contextlib.nullcontext()
        ):
            return run_command(runner, args, collection)
    except (
        FactUsageError,
        FactCollectionError,
        FactWriteError,
        FileExistsError,
        UnreadableFileError,
    ) as error:
        return fact_error_status(name, error, group=group)
