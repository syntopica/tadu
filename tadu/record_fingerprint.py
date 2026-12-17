"""The fingerprint of what a model reads in a record."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

from tadu.fact_normal_form import fact_normal_form
from tadu.fingerprint_keys import FINGERPRINT_KEYS
from tadu.indexed_record import indexed_record
from tadu.record_kind_name import record_kind_name
from tadu.rested_on import rested_on
from tadu.support_fate import support_fate

if TYPE_CHECKING:
    from tadu.record_index import RecordIndex


def record_fingerprint(index: RecordIndex, record_id: str) -> str | None:
    """`v1:sha256:` over the record's own words and all under it; None when it cannot be read."""
    found = indexed_record(index, record_id)
    if found is None:
        return None
    record = found[1]
    kind = record_kind_name(record_id)
    # an empty text or list is null too: tadu fmt drops it
    # keys: the names of one kind, each once
    body: dict[str, object] = {
        key: None if record.get(key) in ("", []) else record.get(key)
        for key in FINGERPRINT_KEYS[kind]
    }
    if isinstance(sources := body.get("sources"), list):
        body["sources"] = [
            {k: v for k, v in s.items() if k != "checks"} if isinstance(s, dict) else s
            for s in sources
        ]
    if kind == "finding":
        # keys: a finding lists each id once
        body["under"] = {
            one: {"digest": record_fingerprint(index, one), "fate": support_fate(index, one)}
            for one in rested_on(record)
        }
    said = fact_normal_form({"v": 1, "id": record_id, **body})
    return "v1:sha256:" + hashlib.sha256(said).hexdigest()
