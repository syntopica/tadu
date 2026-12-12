"""Add the options that describe one source of a fact."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_option_flag import fact_option_flag
from tadu.fact_source_option_fields import FACT_SOURCE_OPTION_FIELDS

if TYPE_CHECKING:
    import argparse


def add_fact_source_arguments(parser: argparse.ArgumentParser) -> None:
    """One option per source field, left unset unless given; each kind takes only its own."""
    group = parser.add_argument_group("source options", "which apply depends on the source kind")
    for field in FACT_SOURCE_OPTION_FIELDS:
        group.add_argument(
            fact_option_flag(field),
            dest=f"source_{field}",
            type=int if field == "page" else str,
            default=None,
            metavar=field.upper(),
            help=f"the source's {field.replace('_', ' ')}",
        )
