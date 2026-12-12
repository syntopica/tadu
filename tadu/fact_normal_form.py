"""The bytes a fact's seal covers: the fact without its seal, sorted and compact."""

from __future__ import annotations

import json


def fact_normal_form(fact: dict[str, object]) -> bytes:
    """Return the bytes the fact's seal covers."""
    body = {key: value for key, value in fact.items() if key != "seal"}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return text.encode()
