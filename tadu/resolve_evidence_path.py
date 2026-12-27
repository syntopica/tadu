"""Find the file a source names, inside its evidence root."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.evidence_error import EvidenceError
from tadu.resolved_path import resolved_path
from tadu.signed_in_login import SIGNED_IN_LOGIN

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.fact_collection import FactCollection


def resolve_evidence_path(
    collection: FactCollection, source: dict[str, object], *, folders: bool = False
) -> Path:
    """The real file of a source, or folder with `folders`; `EvidenceError` when it escapes or is missing."""
    name = source.get("root")
    base = collection.directory
    if name is not None:
        root = collection.evidence_roots.get(str(name))
        if root is None:
            msg = f"evidence root {name} is not defined"
            if SIGNED_IN_LOGIN.get() is not None:
                msg = f"evidence root {name} is not read on a board people sign in to"
            raise EvidenceError("V009", msg)  # noqa: EM101 - a code, not a message
        base = collection.directory / root
    base = resolved_path(base, "V009", "evidence root")
    if not base.is_dir():
        msg = f"evidence root {base} is missing on this machine"
        raise EvidenceError("V009", msg)  # noqa: EM101 - a code, not a message
    if "\0" in str(source.get("path")):
        msg = "evidence path holds a NUL byte"
        raise EvidenceError("V020", msg)  # noqa: EM101 - a code, not a message
    target = resolved_path(base / str(source.get("path")), "V020", "evidence path")
    if not target.is_relative_to(base):
        msg = f"evidence path {source.get('path')} escapes its root"
        raise EvidenceError("V020", msg)  # noqa: EM101 - a code, not a message
    if not (target.is_file() or (folders and target.is_dir())):
        msg = f"evidence file {target} is missing on this machine"
        raise EvidenceError("V009", msg)  # noqa: EM101 - a code, not a message
    return target
