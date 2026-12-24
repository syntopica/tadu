"""The assessments of a collection, by the record they judge."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.assessment_record_kind import ASSESSMENT_KIND
from tadu.counted import counted
from tadu.print_fact_warnings import print_fact_warnings
from tadu.read_record_files import read_record_files
from tadu.record_problems import record_problems

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def collection_assessments(collection: FactCollection) -> dict[str, list[dict[str, object]]]:
    """Oldest first. A warning on stderr counts the files left out because they cannot be read."""
    found: dict[str, list[dict[str, object]]] = {}
    broken = 0
    for file in read_record_files(collection.directory, ASSESSMENT_KIND):
        if file.data is None or record_problems(file.data, ASSESSMENT_KIND, collection)[0]:
            broken += 1
        else:
            found.setdefault(str(file.data["of"]), []).append(file.data)
    if broken:
        where = collection.directory / ASSESSMENT_KIND.folder
        left = f"tadu assessment: left out {counted(broken, 'file')} of {where} that cannot be read"
        print_fact_warnings((f"{left}: run tadu doctor",))
    for items in found.values():
        items.sort(key=lambda a: (str(a["assessed"]), str(a["id"])))
    return found
