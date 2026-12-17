"""Read every fact file of a collection."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_layout import FACT_CLOSED, FACT_OPEN
from tadu.read_json_folder import read_json_folder

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection
    from tadu.fact_file import FactFile


def read_fact_files(collection: FactCollection) -> tuple[FactFile, ...]:
    """The `*.json` files directly under `open/` and `closed/`, sorted by path, never filtered."""
    directory = collection.directory
    return (*read_json_folder(directory, FACT_OPEN), *read_json_folder(directory, FACT_CLOSED))
