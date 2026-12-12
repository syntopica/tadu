"""A fact file's text: known keys in table order, unknown keys, then x- keys."""

from __future__ import annotations

import json

from tadu.fact_key_order import FACT_KEY_ORDER


def canonical_fact_text(fact: dict[str, object]) -> str:
    """Return the fact as its canonical file text."""
    known = [key for key in FACT_KEY_ORDER if key in fact]
    rest = sorted(key for key in fact if key not in FACT_KEY_ORDER)
    ordered = (
        known
        + [key for key in rest if not key.startswith("x-")]
        + [key for key in rest if key.startswith("x-")]
    )
    # keys: ordered holds each key of the fact once
    body = {key: fact[key] for key in ordered if key == "value" or fact[key] not in (None, "", [])}
    return json.dumps(body, indent=2, ensure_ascii=False) + "\n"
