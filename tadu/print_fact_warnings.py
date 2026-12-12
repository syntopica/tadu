"""Print the warnings of a fact command."""

from __future__ import annotations

import sys


def print_fact_warnings(warnings: tuple[str, ...]) -> None:
    """One line each on stderr."""
    for warning in warnings:
        print(warning, file=sys.stderr)
