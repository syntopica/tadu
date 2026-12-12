"""Whether a working-tree fact differs from a committed normal form."""

from __future__ import annotations

import json

from tadu.fact_normal_form import fact_normal_form


def working_fact_differs(now: dict[str, object], form: bytes) -> bool:
    """True when `now` is not the fact `form` holds.

    A record from a newer tadu (its `tadu` above the committed one, V002) is compared without
    its `tadu` key on both sides, so a version bump alone is no change.
    """
    reference = json.loads(form)
    version = now.get("tadu")
    if type(version) is int and version > reference.get("tadu", 0):
        reference.pop("tadu", None)
        now = {key: value for key, value in now.items() if key != "tadu"}
    return fact_normal_form(now) != fact_normal_form(reference)
