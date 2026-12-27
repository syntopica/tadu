"""What a tool says about arguments that exclude each other."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from tadu.param import Param


def group_rule(params: tuple[Param, ...], group: str) -> str:
    """`Give exactly one of ...`, or `at most one` for a group that may be left out."""
    members = [param for param in params if param.exclusive == group]
    amount = "exactly" if members[0].required else "at most"
    return f"Give {amount} one of {', '.join(f'`{param.name}`' for param in members)}."
