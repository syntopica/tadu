"""Keep where a move goes, before its first write."""

from __future__ import annotations

import json
import sys
from typing import TYPE_CHECKING

from tadu.shown_text import shown_text
from tadu.stopped_move_path import stopped_move_path
from tadu.write_temp_sibling import write_temp_sibling

if TYPE_CHECKING:
    from tadu.move_group import MoveGroup


def save_move_start(group: MoveGroup) -> None:
    """One file per task, for stopped_move_refusal; a failure is said on stderr, never raised.

    The two backlogs alone let the same command finish a stopped move. This only tells a later
    move of the task to a third repository that a copy was left in the second.
    """
    text = f"{json.dumps({'version': 1, 'to': str(group.target.resolve())})}\n"
    try:
        for task_id in group.found:
            path = stopped_move_path(group.source, task_id)
            # writes: this machine's state directory, never a repository
            path.parent.mkdir(parents=True, exist_ok=True)
            temporary = write_temp_sibling(path, text, 0o600)
            try:
                # writes: tadu's own file about this move; the last one wins
                temporary.replace(path)
            finally:
                # writes: the temporary file, still there only when the replace failed
                temporary.unlink(missing_ok=True)
    except (OSError, RuntimeError) as error:
        said = shown_text(str(error), 1000)
        print(f"tadu move: note: where it goes was not saved: {said}", file=sys.stderr)
