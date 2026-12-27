"""The sync command."""

from __future__ import annotations

import difflib
import sys
from pathlib import Path

from tadu.is_task_backlog import is_task_backlog
from tadu.make_parent_directory import make_parent_directory
from tadu.read_sync_source import read_sync_source
from tadu.rule_block_after import rule_block_after
from tadu.rule_block_text import rule_block_text
from tadu.same_ignoring_wrapping import same_ignoring_wrapping
from tadu.sync_target import sync_target
from tadu.task_rule_block_text import task_rule_block_text
from tadu.write_if_unchanged import write_if_unchanged


def run_sync(  # noqa: PLR0913
    path: str,
    file: str | None,
    *,
    write: bool,
    adopt_legacy: bool,
    task_backlog: bool = False,
    brief: bool = False,
) -> int:
    """Print the diff for the rule block; apply it only with write, to the text that was read.

    A new file starts with the opening text its agent needs, such as Cursor's front matter.
    `task_backlog` asks for the format 2 block before .tadu/tadu.json exists, and `brief`
    for the name of the written file instead of its diff (tadu init).
    """
    root = Path(path)
    if not root.is_dir():
        print(f"{root}: not a directory", file=sys.stderr)
        return 2
    candidate, opening = sync_target(root, file)
    source = read_sync_source(candidate, root)
    if source is None:
        return 2
    target, before = source
    text = task_rule_block_text() if task_backlog or is_task_backlog(root) else rule_block_text()
    after = rule_block_after(before, text, opening, adopt_legacy=adopt_legacy)
    if after is None:
        print(f"{candidate}: ends inside an open code fence; close it first", file=sys.stderr)
    elif same_ignoring_wrapping(after, before):
        print(f"{candidate}: up to date")
        after = before
    if after is None or after == before:
        return 2 if after is None else 0
    if not brief:
        old, new = before.splitlines(keepends=True), after.splitlines(keepends=True)
        print("".join(difflib.unified_diff(old, new, str(candidate), str(candidate))))
    saved = not write or (
        make_parent_directory(target) and write_if_unchanged(target, before, after)
    )
    if brief and saved:
        print(f"{candidate}: wrote the rule block that tells coding agents how to use tadu")
    return 0 if saved else 2
