"""Every per-file finding of one fact collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.claimed_stale_findings import claimed_stale_findings
from tadu.fact_current_findings import fact_current_findings
from tadu.fact_duplicate_findings import fact_duplicate_findings
from tadu.fact_form_findings import fact_form_findings
from tadu.fact_record_findings import fact_record_findings
from tadu.fact_seal_findings import fact_seal_findings
from tadu.fact_secret_findings import fact_secret_findings
from tadu.fact_supersede_findings import fact_supersede_findings
from tadu.sound_fact_files import sound_fact_files

if TYPE_CHECKING:
    from datetime import date

    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile
    from tadu.fact_index import FactIndex
    from tadu.finding import Finding


def fact_file_findings(
    collection: FactCollection, files: tuple[FactFile, ...], index: FactIndex, today: date
) -> tuple[Finding, ...]:
    """V001 to V006, V010 (seal), V011, V012, V014, V015, V017, V018 and V021 of one collection.

    A file that is unreadable, invalid or from a newer tadu gets its record finding only.
    """
    found: list[Finding] = [f for file in files for f in fact_record_findings(file, collection)]
    sound = sound_fact_files(files, collection)
    for file, data in sound:
        text = file.path.read_text(encoding="utf-8")
        found += fact_form_findings(file, data, text, collection)
        found += fact_seal_findings(file.path, data)
        found += fact_secret_findings(file.path, text)
        found += fact_supersede_findings(file.path, data, collection, index)
        found += claimed_stale_findings(file.path, data, collection, today)
    return (*found, *fact_duplicate_findings(sound), *fact_current_findings(sound, index))
