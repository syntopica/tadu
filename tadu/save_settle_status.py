"""Keep the result of a settle for `tadu inbox`."""

from __future__ import annotations

import json
import sys
from datetime import UTC
from typing import TYPE_CHECKING

from tadu.settle_status_path import settle_status_path
from tadu.shown_text import shown_text
from tadu.write_temp_sibling import write_temp_sibling

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.settle_status import SettleStatus


def save_settle_status(workspace: Path, status: SettleStatus) -> None:
    """Replace the workspace's status file; a failure is said on stderr, never raised."""
    saved = {
        "version": 1,
        "at": status.at.astimezone(UTC).isoformat(),
        "result": status.result,
        "links": status.links,
        "person": status.person,
    }
    try:
        path = settle_status_path(workspace)
        # writes: this machine's state directory, never a repository
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = write_temp_sibling(path, f"{json.dumps(saved)}\n", 0o600)
        try:
            # writes: tadu's own status file; the last run wins, even over a broken one
            temporary.replace(path)
        finally:
            # writes: the temporary file, still there only when the replace failed
            temporary.unlink(missing_ok=True)
    except (OSError, RuntimeError) as error:
        said = shown_text(str(error), 1000)
        print(f"tadu settle: the last result was not saved: {said}", file=sys.stderr)
