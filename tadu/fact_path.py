"""The file a fact belongs in."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_folder import FACT_FOLDER

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def fact_path(collection: FactCollection, fact: dict[str, object]) -> Path:
    """`<dir>/<folder of its state>/<id>.json`; the state must be a valid one."""
    return collection.directory / FACT_FOLDER[str(fact["state"])] / f"{fact['id']}.json"
