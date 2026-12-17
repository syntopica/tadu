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
    # keys: fixed names, each once
    body = {key: record.get(key) for key in _KEYS[str(record["record"])]}
    return "sha256:" + hashlib.sha256(fact_normal_form(body)).hexdigest()
