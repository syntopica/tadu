"""The finding, check and assessment commands: run one subcommand of any."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.run_collection_command import run_collection_command

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_record(args: argparse.Namespace, today: date) -> int:
    """Run `run_<command>_<subcommand>`; its exit status. `args.today` carries the day."""
    args.today = today
    name = args.record_command
    return run_collection_command(args, args.command, name, f"run_{args.command}_{name}")
