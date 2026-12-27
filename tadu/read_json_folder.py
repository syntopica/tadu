"""Read the JSON files of one folder of a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_file import FactFile
from tadu.parse_strict_json import parse_strict_json
from tadu.path_leads_out import path_leads_out
from tadu.signed_in_login import SIGNED_IN_LOGIN

if TYPE_CHECKING:
    from pathlib import Path


def read_json_folder(directory: Path, folder: str) -> tuple[FactFile, ...]:
    """The `*.json` files directly under `directory/folder`, sorted by path, never filtered.

    For a signed-in person, a file that a link leads out of the collection is a problem, unread:
    whoever can push the link would show them any file of the server.
    """
    out = []
    signed_in = SIGNED_IN_LOGIN.get() is not None
    for path in sorted((directory / folder).glob("*.json")):
        if signed_in and path_leads_out(directory.resolve(), path):
            problem = "not shown: a symbolic link leads it out of the collection"
            out.append(FactFile(path, folder, None, problem))
            continue
        try:
            with path.open(encoding="utf-8", newline="") as handle:
                text = handle.read()
            parsed = parse_strict_json(text)
        except (OSError, ValueError) as error:  # ValueError includes StrictJsonError
            out.append(FactFile(path, folder, None, str(error)))
            continue
        if isinstance(parsed, dict):
            out.append(FactFile(path, folder, parsed, None, text))
        else:
            out.append(FactFile(path, folder, None, "not a JSON object"))
    return tuple(out)
