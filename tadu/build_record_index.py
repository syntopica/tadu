"""Index the findings and checks of every collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.read_json_folder import read_json_folder
from tadu.record_index import RecordIndex
from tadu.record_kinds import RECORD_KINDS
from tadu.record_problems import record_problems

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_index import FactIndex


def build_record_index(facts: FactIndex) -> RecordIndex:
    """Key them by id (first path wins); a structurally broken file is left to doctor."""
    found: dict[str, dict[str, tuple[FactCollection, dict[str, object]]]] = {}
    for kind in RECORD_KINDS.values():
        here: dict[str, tuple[FactCollection, dict[str, object]]] = {}
        for collection in facts.collections:
            for file in read_json_folder(collection.directory, kind.folder):
                if file.data is not None and not record_problems(file.data, kind, collection)[0]:
                    here.setdefault(str(file.data["id"]), (collection, file.data))
        # keys: one entry per kind
        found[kind.name] = here
    corrected: dict[str, list[str]] = {}
    for finding_id, (_, finding) in found["finding"].items():
        if "corrects" in finding:
            corrected.setdefault(str(finding["corrects"]), []).append(finding_id)
    return RecordIndex(
        facts,
        found["finding"],
        found["check"],
        {old: tuple(sorted(new)) for old, new in corrected.items()},
    )
