"""What doctor says about a collection file it cannot check further."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.finding import Finding

if TYPE_CHECKING:
    from tadu.fact_file import FactFile

_VERSION = 2


def unreadable_file_findings(file: FactFile) -> tuple[Finding, ...]:
    """V001 for a file that is not a JSON object, V002 for a newer envelope, else none."""
    path = str(file.path)
    if file.data is None:
        return (Finding("V001", "error", path, 0, str(file.problem)),)
    version = file.data.get("tadu")
    if type(version) is int and version > _VERSION:
        message = (
            f"written by tadu format {version}; this tool knows {_VERSION} and will not rewrite it"
        )
        return (Finding("V002", "warning", path, 0, message),)
    return ()
