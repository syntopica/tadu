"""The git checkout that holds a fact collection's directory."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.checkout_top import checkout_top
from tadu.fact_usage_error import FactUsageError

if TYPE_CHECKING:
    from pathlib import Path


def fact_checkout(directory: Path) -> Path:
    """The checkout root above `directory`, which need not exist yet; FactUsageError outside git."""
    nearest = next(p for p in (directory, *directory.parents) if p.is_dir())
    top = checkout_top(nearest)
    if top is None:
        msg = f"{directory} is not inside a git checkout: facts need history to be sealed"
        raise FactUsageError(msg)
    return top
