"""The person a verifying or closing command is declared by."""

from __future__ import annotations

from tadu.fact_write_error import FactWriteError


def fact_person_by(text: str) -> str:
    """`text` trimmed; FactWriteError when blank or an agent:<name> id."""
    by = text.strip()
    if not by or by.lower().startswith("agent:"):
        msg = "by: must be a person, never agent:<name>"
        raise FactWriteError((msg,))
    return by
