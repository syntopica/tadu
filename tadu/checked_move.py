"""Move a backlog out of todo/, after checking that what is left to finish can be done."""

from __future__ import annotations

import contextlib
import io
from typing import TYPE_CHECKING

from tadu.finish_leftovers import finish_leftovers
from tadu.run_move import run_move

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.backlog_move import BacklogMove


def checked_move(root: Path, plan: BacklogMove, *, leftovers: bool, write: bool) -> int:
    """Exit 2, moving nothing, when the move or, with `leftovers`, the step after it is refused.

    A dry run prints that step itself, so here it only runs, unprinted, before a real move.
    """
    if leftovers and write and not plan.conflicts:
        with contextlib.redirect_stdout(io.StringIO()):
            code = finish_leftovers(root, write=False)
        if code:
            return code
    return run_move(root, plan, write=write)
