"""Finish a migration whose TODO.md or TODO_LOG.md is still beside the task backlog."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.complete_migration import complete_migration
from tadu.ignored_move_refusal import ignored_move_refusal
from tadu.link_refusal import link_refusal
from tadu.migration_probes import migration_probes
from tadu.todo_folder import todo_folder
from tadu.unmerged_refusal import unmerged_refusal
from tadu.v1_texts import v1_texts

if TYPE_CHECKING:
    from pathlib import Path


def finish_leftovers(root: Path, *, write: bool) -> int:
    """Bring all the files hold into .tadu/, then remove them.

    However they came to be there (a migration that stopped, by this tadu or an older one,
    files edited or added since), each item merges into its task or becomes one, and the
    files go only once nothing they hold is missing. Text outside the items becomes tasks, as
    by a first migration. Exit 2 when git has them half merged, or ignores one
    place only, or when a link leads .tadu/ elsewhere.
    """
    refusal = (
        link_refusal(root, [todo_folder(root)])
        or unmerged_refusal(root)
        or ignored_move_refusal(root, migration_probes(root))
    )
    if refusal:
        print(f"tadu migrate: {root}: {refusal}", file=sys.stderr)
        return 2
    texts = v1_texts(root)
    return complete_migration(root, texts, None, write=write)
