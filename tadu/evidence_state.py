"""What a piece of evidence is on this machine."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError
from tadu.file_sha256 import file_sha256
from tadu.resolve_evidence_path import resolve_evidence_path

if TYPE_CHECKING:
    from tadu.fact_collection import FactCollection


def evidence_state(collection: FactCollection, source: dict[str, object]) -> str:
    """A file, a folder, missing, outside its root, unreadable or not the file that was recorded."""
    try:
        target = resolve_evidence_path(collection, source, folders=True)
        if target.is_dir():
            return "folder"
        same = source.get("sha256") in (None, file_sha256(target))
    except EvidenceError as error:
        return "missing on this machine" if error.code == "V009" else "outside its root"
    except OSError:
        return "file that cannot be read here"
    return "file" if same else "file, different from the recorded hash"
