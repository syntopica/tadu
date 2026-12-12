"""Check the state rules one fact file can show."""

from __future__ import annotations

import re

from tadu.is_fact_date import is_fact_date

_SEAL = re.compile(r"sha256:[0-9a-f]{64}")
_OPEN_BANNED = ("verified", "verified_by", "seal", "closed", "resolution")
_NEEDS = {
    "verified": ("sources", "verified", "verified_by", "seal"),
    "refuted": ("sources", "closed", "resolution"),
    "dropped": ("closed", "resolution"),
}


def fact_state_problems(fact: dict[str, object]) -> tuple[str, ...]:
    """Problems named by the key the state rule concerns."""
    state = fact.get("state")
    out = [
        f"{k}: not allowed on a claimed fact"
        for k in _OPEN_BANNED
        if state == "claimed" and k in fact
    ]
    out += [f"{k}: required when {state}" for k in _NEEDS.get(str(state), ()) if k not in fact]
    if "sources" in fact and fact["sources"] in ([], None) and state in ("verified", "refuted"):
        out.append("sources: needs at least one source")
    out += [
        f"{k}: must be a real day YYYY-MM-DD"
        for k in ("verified", "closed")
        if k in fact and not is_fact_date(fact[k])
    ]
    by = fact.get("verified_by")
    if "verified_by" in fact and not (
        isinstance(by, str) and by.strip() and not by.lower().startswith("agent:")
    ):
        out.append("verified_by: must be a person, never agent:<name>")
    seal = fact.get("seal")
    if "seal" in fact and not (isinstance(seal, str) and _SEAL.fullmatch(seal)):
        out.append("seal: must be sha256: and 64 lowercase hex digits")
    resolution = fact.get("resolution")
    if "resolution" in fact and not (
        isinstance(resolution, str) and resolution.strip() and "\n" not in resolution
    ):
        out.append("resolution: must be one non-empty line")
    return tuple(out)
