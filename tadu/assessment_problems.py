"""Check what only an assessment holds."""

from __future__ import annotations

import re

from tadu.assessment_look_problems import assessment_look_problems
from tadu.assessment_verdict_problems import assessment_verdict_problems
from tadu.record_id_is import record_id_is
from tadu.settlement_problems import settlement_problems

_MODEL = re.compile(r"[a-z0-9._-]+/[a-z0-9._-]+")
_SEEN = re.compile(r"v1:sha256:[0-9a-f]{64}")


def assessment_problems(record: dict[str, object]) -> tuple[str, ...]:
    """Problems of the target, the model, the verdict, what was looked at and the settlements."""
    out = []
    if "of" in record and not any(record_id_is(record["of"], p) for p in ("f-", "n-", "c-")):
        out.append("of: must be the id of a fact, finding or check")
    if "model" in record and not _MODEL.fullmatch(str(record["model"])):
        out.append("model: must be <maker>/<model>, in lowercase letters, digits, '.', '_' and '-'")
    if "independent" in record and not isinstance(record["independent"], bool):
        out.append("independent: must be true or false")
    if "seen" in record and not _SEEN.fullmatch(str(record["seen"])):
        out.append("seen: must be the fingerprint that tadu assessment brief gives")
    return (
        *out,
        *assessment_verdict_problems(record),
        *assessment_look_problems(record),
        *settlement_problems(record),
    )
