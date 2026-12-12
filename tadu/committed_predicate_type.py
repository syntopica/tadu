"""A predicate's value type in a manifest as a commit held it."""

from __future__ import annotations

import json
from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_MANIFEST
from tadu.history_error import HistoryError
from tadu.run_git import run_git

if TYPE_CHECKING:
    from pathlib import Path


def committed_predicate_type(top: Path, commit: str, directory: str, name: str) -> str | None:
    """The `value` type of predicate `name` at `commit`; None when the manifest does not say."""
    try:
        text = run_git(top, ("show", f"{commit}:./{directory}/{FACT_MANIFEST}"))
        raw = json.loads(text)
    except (HistoryError, ValueError):
        return None
    predicates = raw.get("predicates") if isinstance(raw, dict) else None
    declared = predicates.get(name) if isinstance(predicates, dict) else None
    value = declared.get("value") if isinstance(declared, dict) else None
    return value if isinstance(value, str) else None
