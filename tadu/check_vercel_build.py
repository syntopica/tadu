"""Check that a push of the backlog alone does not deploy the repository's Vercel project."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding
from tadu.read_text_exact import read_text_exact

if TYPE_CHECKING:
    from pathlib import Path


def check_vercel_build(root: Path) -> tuple[Finding, ...]:
    """P002 when a repository linked to Vercel has no vercel.json that mentions `.tadu`."""
    config = root / "vercel.json"
    if config.is_file():
        if ".tadu" in read_text_exact(config):
            return ()
    elif not (root / ".vercel" / "project.json").is_file():
        return ()
    message = (
        "a push that changes only .tadu/ can deploy this Vercel project; set an ignoreCommand "
        "that excludes .tadu, as docs/doctor.md shows"
    )
    return (Finding("P002", "warning", str(config), 0, message),)
