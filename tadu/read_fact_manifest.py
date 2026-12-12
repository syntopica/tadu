"""Read a manifest file as a JSON object."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.fact_collection_error import FactCollectionError
from tadu.parse_strict_json import parse_strict_json

if TYPE_CHECKING:
    from pathlib import Path


def read_fact_manifest(manifest: Path) -> dict[str, object]:
    """The manifest's JSON object, or FactCollectionError when it cannot be read."""
    try:
        raw = parse_strict_json(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise FactCollectionError(manifest, (f"cannot read: {error}",)) from error
    if not isinstance(raw, dict):
        raise FactCollectionError(manifest, ("cannot read: must be a JSON object",))
    return raw
