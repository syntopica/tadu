"""Read the evidence roots of a manifest."""

from __future__ import annotations

from pathlib import Path


def read_evidence_roots(roots: dict[str, str], problems: list[str]) -> dict[str, Path]:
    """Each root as a path with `~` expanded; a defect is a problem and drops the root.

    A root is a defect when it is empty, holds a NUL byte, or starts with `~user` for a user
    this machine does not know.
    """
    out: dict[str, Path] = {}
    for name, text in roots.items():
        if not text.strip():
            problems.append(f"evidence_roots.{name}: must not be empty")
        elif "\0" in text:
            problems.append(f"evidence_roots.{name}: must not hold a NUL byte")
        else:
            try:
                # keys: `roots` is a dict, so each name comes once
                out[name] = Path(text).expanduser()
            except RuntimeError:
                problems.append(f"evidence_roots.{name}: home directory of {text} is unknown")
    return out
