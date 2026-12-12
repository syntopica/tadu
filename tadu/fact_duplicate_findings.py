"""A fact in both state folders: V018."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding

if TYPE_CHECKING:
    from tadu.fact_file import FactFile


def fact_duplicate_findings(
    sound: tuple[tuple[FactFile, dict[str, object]], ...],
) -> tuple[Finding, ...]:
    """V018 on each file of an id that sits in both `open/` and `closed/`: a close stopped halfway."""
    folders: dict[str, set[str]] = {}
    for file, data in sound:
        folders.setdefault(str(data.get("id")), set()).add(file.folder)
    return tuple(
        Finding(
            "V018",
            "error",
            str(file.path),
            0,
            "also in the other state folder: run the close again",
        )
        for file, data in sound
        if len(folders[str(data.get("id"))]) > 1
    )
