"""Remove what save_move_start kept, once the move is done."""

from __future__ import annotations

import contextlib
from typing import TYPE_CHECKING

from tadu.stopped_move_path import stopped_move_path

if TYPE_CHECKING:
    from tadu.move_group import MoveGroup


def forget_move_start(group: MoveGroup) -> None:
    """A file that cannot be removed does no harm: its task is no longer open here."""
    with contextlib.suppress(OSError, RuntimeError):
        for task_id in group.found:
            # writes: tadu's own file about this move, in this machine's state directory
            stopped_move_path(group.source, task_id).unlink(missing_ok=True)
