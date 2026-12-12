"""Check one source of a fact."""

from __future__ import annotations

import re

from tadu.document_checks_problems import document_checks_problems
from tadu.fact_source_date_fields import FACT_SOURCE_DATE_FIELDS
from tadu.fact_source_fields import FACT_SOURCE_FIELDS
from tadu.is_fact_date import is_fact_date
from tadu.is_filled_text import is_filled_text

_SHA = re.compile(r"[0-9a-f]{64}")


def source_problems(source: dict[str, object]) -> tuple[str, ...]:
    """Problems named by the key path inside the source, such as `quote: required`."""
    kind = source.get("kind")
    if not (isinstance(kind, str) and kind in FACT_SOURCE_FIELDS):
        return (f"kind: must be one of {', '.join(FACT_SOURCE_FIELDS)}",)
    out = [
        f"{k}: required" for k in FACT_SOURCE_FIELDS[str(kind)] if not is_filled_text(source.get(k))
    ]
    out += [
        f"{k}: must be a real day YYYY-MM-DD"
        for k in FACT_SOURCE_DATE_FIELDS
        if is_filled_text(source.get(k)) and not is_fact_date(source[k])
    ]
    if kind == "ruling" and not (
        is_filled_text(source.get("ecli")) or is_filled_text(source.get("number"))
    ):
        out.append("ecli: required unless number is given")
    if kind == "message" and source.get("channel") not in (None, "mail", "chat"):
        out.append("channel: must be mail or chat")
    if is_filled_text(source.get("sha256")) and not _SHA.fullmatch(str(source["sha256"])):
        out.append("sha256: must be 64 lowercase hex digits")
    is_hashed = is_filled_text(source.get("path")) and is_filled_text(source.get("sha256"))
    if "checks" in source:
        out += (
            document_checks_problems(source["checks"])
            if kind == "document" or (kind == "ruling" and is_hashed)
            else ["checks: only on a document source"]
        )
    return tuple(out)
