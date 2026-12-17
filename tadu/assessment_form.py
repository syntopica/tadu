"""The form a model fills in."""

from __future__ import annotations

import json


def assessment_form(record_id: str, fingerprint: str) -> str:
    """The JSON of `assessment add --answer`, with the record and what was read filled in."""
    form: dict[str, object] = {
        "of": record_id,
        "seen": fingerprint,
        "model": "",
        "verdict": "",
        "confidence": None,
        "did": [],
        "looked_at": [],
        "reason": [],
        "independent": None,
        "assessed": "",
    }
    return json.dumps(form, indent=2)
