"""The findings of one fact file's name, folder and layout: V003 and V004."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.canonical_fact_text import canonical_fact_text
from tadu.fact_fmt_text import fact_fmt_text
from tadu.fact_folder import FACT_FOLDER
from tadu.finding import Finding

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile


def fact_form_findings(
    file: FactFile, data: dict[str, object], text: str, collection: FactCollection
) -> tuple[Finding, ...]:
    """V004 for a file name that is not its id or a folder that is not its state's; V003 for layout."""
    path = str(file.path)
    found: list[Finding] = []
    if file.path.stem != data.get("id"):
        found.append(
            Finding("V004", "error", path, 0, f"file name differs from id {data.get('id')}")
        )
    folder = FACT_FOLDER[str(data.get("state"))]
    if file.folder != folder:
        message = f"a {data.get('state')} fact belongs in {folder}/, not {file.folder}/"
        found.append(Finding("V004", "error", path, 0, message))
    if text != canonical_fact_text(data):
        message = (
            "not in canonical form; run tadu fmt"
            if fact_fmt_text(collection, data, text) is not None
            else "not in canonical form; tadu fmt leaves it alone, as rewriting would change its content"
        )
        found.append(Finding("V003", "warning", path, 0, message))
    return tuple(found)
