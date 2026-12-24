"""The command-line parser, built once per process."""

from __future__ import annotations

import functools
from typing import TYPE_CHECKING

from tadu.build_parser import build_parser
from tadu.config_slots import config_slots

if TYPE_CHECKING:
    import argparse

    from tadu.config_slot import ConfigSlot


@functools.cache
def command_line_parser(
    description: str | None,
) -> tuple[
    argparse.ArgumentParser,
    dict[str, argparse.ArgumentParser],
    dict[str, dict[str, ConfigSlot]],
]:
    """`tadu`'s parser, each command's parser, and each command's settable options.

    A server (MCP, the board) runs every call as a command line; those calls take turns
    (OPERATION_LOCK), and parsing leaves the parser as it was, so they share this one.
    """
    parser, commands = build_parser(description)
    return parser, commands, config_slots(commands)
