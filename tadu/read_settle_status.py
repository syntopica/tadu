"""Read the result of the last settle."""

from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING

from tadu.parse_json import parse_json
from tadu.settle_status import SettleStatus
from tadu.settle_status_path import settle_status_path

if TYPE_CHECKING:
    from pathlib import Path


def read_settle_status(workspace: Path) -> SettleStatus | None:
    """None, as if settle never ran, for a file that is missing, broken or of another version."""
    try:
        read = parse_json(settle_status_path(workspace).read_text(encoding="utf-8"))
        data = read if isinstance(read, dict) else {}
        # type(), not isinstance(): true is not 1
        numbers = [data["version"], data["links"], data["person"]]
        if any(type(n) is not int or n < 0 for n in numbers) or numbers[0] != 1:
            return None
        at = datetime.fromisoformat(data["at"])
        if at.tzinfo is None or data["result"] not in ("ran", "failed"):
            return None
    except (OSError, RuntimeError, ValueError, TypeError, KeyError):
        return None
    return SettleStatus(at, data["result"], numbers[1], numbers[2])
