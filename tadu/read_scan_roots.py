"""Check the evidence roots that scan entries name."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.split_scan_entry import split_scan_entry
from tadu.valid_glob import valid_glob

if TYPE_CHECKING:
    from pathlib import Path


def read_scan_roots(
    globs: tuple[str, ...], key: str, roots: dict[str, Path], problems: list[str]
) -> None:
    """A problem for each `<root>:<glob>` entry whose root is undeclared or whose glob is invalid."""
    for number, entry in enumerate(globs):
        root, glob = split_scan_entry(entry)
        if root is None:
            continue
        if root not in roots:
            problems.append(f"{key}[{number}]: evidence root {root} is not defined")
        elif not valid_glob(glob):
            problems.append(f"{key}[{number}]: must be a relative glob without `..`")
