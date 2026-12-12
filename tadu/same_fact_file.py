"""Whether a file already holds a fact."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_normal_form import fact_normal_form
from tadu.parse_strict_json import parse_strict_json
from tadu.strict_json_error import StrictJsonError

if TYPE_CHECKING:
    from pathlib import Path


def same_fact_file(path: Path, fact: dict[str, object]) -> bool:
    """True when the file's normal form equals the fact's; an unreadable file is not the same."""
    try:
        parsed = parse_strict_json(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, StrictJsonError):
        return False
    return isinstance(parsed, dict) and fact_normal_form(parsed) == fact_normal_form(fact)
