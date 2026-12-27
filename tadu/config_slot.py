"""An option a config file may set, as the command line declares it."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import argparse


@dataclass(frozen=True)
class ConfigSlot:
    """The option's argparse action, with the default it was declared with.

    The action itself no longer has it: its default is SUPPRESS, so that an option the
    command line leaves out is missing from the parsed namespace.
    """

    action: argparse.Action
    default: object
