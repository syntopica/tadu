"""Say what a fact command wrote, or would write."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path


def print_fact_saved(command: str, path: Path, *, write: bool, group: str = "fact") -> None:
    """One line naming the file; a dry run says how to write."""
    verb = "wrote" if write else "would write"
    print(f"tadu {group} {command}: {verb} {path}" + ("" if write else " (dry run: add --write)"))
