"""Stop before reading a backlog written in a newer format."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.newer_format_error import NewerFormatError
from tadu.parse_json import parse_json
from tadu.task_format_version import TASK_FORMAT_VERSION

if TYPE_CHECKING:
    from pathlib import Path


def refuse_newer_format(config: Path) -> None:
    """NewerFormatError when .tadu/tadu.json declares a format above TASK_FORMAT_VERSION.

    An older tadu would misread such a backlog and could write format 2 files into it.
    A file that cannot be read or parsed is left to doctor, which names what is wrong.
    """
    try:
        data: object = parse_json(config.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return
    found = data.get("tadu") if isinstance(data, dict) else None
    try:
        # "3" and 3.0 are a newer format too; as text, true and null are no number
        newer = float(str(found)) > TASK_FORMAT_VERSION
    except ValueError:
        return
    if newer:
        from importlib.metadata import version  # noqa: PLC0415 - only on the refusal; startup stays light

        msg = (
            f"{config}: written in tadu format {found}, and tadu {version('tadu')} reads "
            f"format {TASK_FORMAT_VERSION} and older: upgrade tadu"
        )
        raise NewerFormatError(msg)
