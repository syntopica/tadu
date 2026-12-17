"""Read the JSON files of one folder of a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_file import FactFile
from tadu.parse_strict_json import parse_strict_json

if TYPE_CHECKING:
    from pathlib import Path


def read_json_folder(directory: Path, folder: str) -> tuple[FactFile, ...]:
    """The `*.json` files directly under `directory/folder`, sorted by path, never filtered."""
    out = []
    for path in sorted((directory / folder).glob("*.json")):
        try:
            parsed = parse_strict_json(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as error:  # ValueError includes StrictJsonError
            out.append(FactFile(path, folder, None, str(error)))
            continue
        if isinstance(parsed, dict):
            out.append(FactFile(path, folder, parsed, None))
        else:
            out.append(FactFile(path, folder, None, "not a JSON object"))
    return tuple(out)
