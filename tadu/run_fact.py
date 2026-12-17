"""The fact command: run one subcommand of `tadu fact`."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_commands import FACT_COMMANDS
from tadu.run_collection_command import run_collection_command

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_fact(args: argparse.Namespace, today: date) -> int:
    """Run `args.fact_command`; its exit status. `args.today` carries the day."""
    args.today = today
    name = args.fact_command
    return run_collection_command(args, "fact", name, FACT_COMMANDS[name])
