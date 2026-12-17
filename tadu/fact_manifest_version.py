"""Check the version of a manifest."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.newer_format_error import NewerFormatError

if TYPE_CHECKING:
    from pathlib import Path

_VERSION = 2


def fact_manifest_version(manifest: Path, raw: dict[str, object], problems: list[str]) -> int:
    """The version tadu reads, with a problem when `raw` has another; NewerFormatError when higher."""
    version = raw.get("tadu")
    if isinstance(version, int) and not isinstance(version, bool) and version > _VERSION:
        msg = (
            f"{manifest} is format {version}, newer than this tadu reads ({_VERSION}): upgrade tadu"
        )
        raise NewerFormatError(msg)
    if version != _VERSION:
        problems.append(f"tadu: must be {_VERSION}" if "tadu" in raw else "tadu: required")
    return _VERSION
