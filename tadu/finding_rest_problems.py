"""Check what a finding rests on, and the digests that go with it."""

from __future__ import annotations

import re

from tadu.record_id_is import record_id_is

_DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


def finding_rest_problems(finding: dict[str, object]) -> tuple[str, ...]:
    """Problems of `facts`, `checks`, `corrects` and `seen`; whether an id exists is doctor's."""
    out, listed = [], []
    for key, prefix in (("facts", "f-"), ("checks", "c-")):
        ids = finding.get(key)
        here = ids if isinstance(ids, list) else []
        listed += here
        if not all(record_id_is(i, prefix) for i in here):
            out.append(f"{key}: must be a list of {prefix} ids")
    if not listed:
        out.append("facts: a finding needs at least one fact or check")
    if len(set(map(str, listed))) != len(listed):
        out.append("facts: an id is listed twice")
    if "corrects" in finding and not record_id_is(finding["corrects"], "n-"):
        out.append("corrects: must be a finding id")
    elif "corrects" in finding and finding["corrects"] == finding.get("id"):
        out.append("corrects: a finding cannot correct itself")
    seen = finding.get("seen")
    if "seen" in finding and not (
        isinstance(seen, dict)
        and set(seen) == set(map(str, listed))
        and all(isinstance(d, str) and _DIGEST.fullmatch(d) for d in seen.values())
    ):
        out.append("seen: must hold one digest per listed fact and check; tadu writes it")
    return tuple(out)
