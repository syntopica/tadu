"""Read every fact file of a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_file import FactFile
from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.parse_strict_json import parse_strict_json
from tadu.strict_json_error import StrictJsonError

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def read_fact_files(collection: FactCollection) -> tuple[FactFile, ...]:
    """The `*.json` files directly under `open/` and `closed/`, sorted by path, never filtered."""
    out = []
    for folder in (FACT_OPEN, FACT_CLOSED):
        for path in sorted((collection.directory / folder).glob("*.json")):
            try:
                parsed = parse_strict_json(path.read_text(encoding="utf-8"))
            except (OSError, ValueError, StrictJsonError) as error:
                out.append(FactFile(path, folder, None, str(error)))
                continue
            if isinstance(parsed, dict):
                out.append(FactFile(path, folder, parsed, None))
            else:
                out.append(FactFile(path, folder, None, "not a JSON object"))
    return tuple(out)
