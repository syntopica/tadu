"""The fact command: run one subcommand of `tadu fact`."""

from __future__ import annotations

import contextlib
import sys
from typing import TYPE_CHECKING

from tadu.backlog_lock import backlog_lock
from tadu.fact_collection_error import FactCollectionError
from tadu.fact_commands import FACT_COMMANDS
from tadu.fact_scope import fact_scope
from tadu.fact_usage_error import FactUsageError
from tadu.fact_write_error import FactWriteError
from tadu.run_command import run_command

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
        collection = fact_scope(args.dir)
        with (
            backlog_lock(collection.directory)
            if getattr(args, "write", False)
            else contextlib.nullcontext()
        ):
            return run_command(FACT_COMMANDS[name], args, collection)
    except (FactUsageError, FactCollectionError) as error:
        print(f"tadu fact {name}: {error}", file=sys.stderr)
        return 2
    except FactWriteError as error:
        for problem in error.problems:
            print(f"tadu fact {name}: {problem}", file=sys.stderr)
        return 1
