"""List the task files a fetched commit has for one backlog."""

from __future__ import annotations

import posixpath
from typing import TYPE_CHECKING

from tadu.fetched_env import FETCHED_ENV
from tadu.git_object_reader import GitObjectReader
from tadu.history_error import HistoryError
from tadu.parse_json import parse_json
from tadu.run_git import run_git
from tadu.task_id_pattern import TASK_ID_PATTERN
from tadu.todo_config_problems import todo_config_problems
from tadu.todo_layout import TASK_SUFFIX, TODO_CONFIG, TODO_DIRS

if TYPE_CHECKING:
    from tadu.remote_tip import RemoteTip


def remote_task_files(tip: RemoteTip, backlog: str) -> dict[str, tuple[str, ...]]:
    """Every task file under the backlog's todo folder, by id, as `<todo folder>//<path inside it>`.

    The `//`, which no git path has, keeps the todo folder known. HistoryError when the commit
    has no valid format 2 tadu.json there.
    """
    folder = posixpath.normpath(posixpath.join(tip.place, backlog))
    # the remote may be at the other side of a move from todo/ to .tadu/
    places = [posixpath.normpath(posixpath.join(folder, name)) for name in TODO_DIRS]
    with GitObjectReader(tip.root, fetched=True) as reader:
        read = [(todo, reader.read(f"{tip.commit}:{todo}/{TODO_CONFIG}")) for todo in places]
    todo, found = next((pair for pair in read if pair[1]), read[0])
    try:
        config: object = parse_json(found[1].decode()) if found else None
    except ValueError:
        config = None
    if not isinstance(config, dict) or todo_config_problems(config):
        msg = f"origin/{tip.branch} has no valid format 2 {todo}/{TODO_CONFIG}"
        raise HistoryError(msg)
    listing = ("ls-tree", "-r", "-z", "--full-tree", "--name-only", tip.commit, "--", todo)
    files: dict[str, tuple[str, ...]] = {}
    for path in run_git(tip.root, listing, env=FETCHED_ENV).split("\0"):
        stem, suffix = posixpath.splitext(posixpath.basename(path))
        if suffix == TASK_SUFFIX and TASK_ID_PATTERN.match(stem):
            # keys: every file of an id is kept in its tuple
            files[stem] = (*files.get(stem, ()), f"{todo}//{path.removeprefix(f'{todo}/')}")
    return files
