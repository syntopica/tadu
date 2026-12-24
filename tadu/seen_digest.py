"""The digest of what a fact or check says, as a finding saw it."""

from __future__ import annotations

import hashlib

from tadu.fact_normal_form import fact_normal_form

_KEYS = {
    "fact": ("subject", "predicate", "value", "statement"),
    "check": ("question", "status", "result"),
}


def seen_digest(record: dict[str, object]) -> str:
    """`sha256:` over the keys a conclusion can rest on; sources, notes and dates are not among them."""
    # a finding rests on facts and checks only, and a check in the index names its kind
    kind = "check" if record.get("record") == "check" else "fact"
    # keys: fixed names, each once
    body = {key: record.get(key) for key in _KEYS[kind]}
    return "sha256:" + hashlib.sha256(fact_normal_form(body)).hexdigest()
