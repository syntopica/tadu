"""Hash a source's file and look for its quote; a read error is a V009 result."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from tadu.file_sha256 import file_sha256
from tadu.quote_check import quote_check
from tadu.source_check import SourceCheck

if TYPE_CHECKING:
    from pathlib import Path


def hash_and_quote(path: Path, source: dict[str, object]) -> SourceCheck:
    """The file's hash and quote result; never raises for a file that cannot be read."""
    try:
        return replace(quote_check(path, source), hash=file_sha256(path))
    except OSError as error:
        return SourceCheck(None, "unchecked", "evidence unreadable", "V009", str(error))
