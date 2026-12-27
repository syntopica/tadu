"""Read a tadu command line, with the defaults config files give it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.apply_config import apply_config
from tadu.command_line_parser import command_line_parser

if TYPE_CHECKING:
    import argparse
    from collections.abc import Mapping


def parse_command_line(
    argv: list[str] | None, environ: Mapping[str, str], description: str | None = None
) -> argparse.Namespace:
    """Parse as argparse does; options left out come from config files, then defaults.

    The command line wins over the workspace's local file, which wins over the user's
    config file. argparse exits on a bad command line; ConfigError or WorkspaceError for a
    file that cannot be used.
    """
    parser, slots = command_line_parser(description)
    args = parser.parse_args(argv)
    apply_config(args, slots.get(args.command, {}), environ)
    return args
