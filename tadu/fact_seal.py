"""The seal of a fact: sha256 over its normal form."""

from __future__ import annotations

import hashlib

from tadu.fact_normal_form import fact_normal_form


def fact_seal(fact: dict[str, object]) -> str:
    """Return the fact's seal: sha256: and 64 hex digits."""
    return "sha256:" + hashlib.sha256(fact_normal_form(fact)).hexdigest()
