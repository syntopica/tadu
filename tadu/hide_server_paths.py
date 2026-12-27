"""Take the server's directories out of what a signed-in person is sent."""

from __future__ import annotations

import json
import re
from pathlib import Path

from tadu.load_local_config import load_local_config
from tadu.load_workspace import load_workspace
from tadu.workspace_error import WorkspaceError


def hide_server_paths(response: tuple[int, bytes, str], workspace: Path) -> tuple[int, bytes, str]:
    """The JSON response with each checkout's path as its key and the workspace's path left out.

    A path is found as it is and as JSON writes it, also inside the text of a command that
    printed JSON. Other responses, and other directories, are unchanged.
    """
    status, body, content_type = response
    if not content_type.startswith("application/json"):
        return response
    names = {str(workspace): "", str(workspace.resolve()): ""}
    try:
        checkouts = load_local_config(workspace, load_workspace(workspace)).paths
    except WorkspaceError:  # only the workspace's own directory is known
        checkouts = {}
    # keys: a directory two repositories share shows one of their keys
    names |= {str(path): key for key, path in checkouts.items()}
    # keys: a path and its JSON spelling stand for the same name
    written = {
        json.dumps(inner, ensure_ascii=False)[1:-1]: name
        for path, name in names.items()
        if Path(path).is_absolute() and path != Path(path).anchor
        for inner in (path, json.dumps(path)[1:-1], json.dumps(path, ensure_ascii=False)[1:-1])
    }
    if not written:
        return response
    longest = "|".join(re.escape(path) for path in sorted(written, key=len, reverse=True))

    def named(found: re.Match[str]) -> str:
        name, slash = written[found[1]], found[2]
        return name + slash if name else "" if slash else "the workspace"

    # a path starts after no part of a name, or after an escaped line end, whose last sign is a letter
    text = re.sub(
        rf"(?:(?<![\w~.-])|(?<=\\[nrt]))({longest})(?![\w-]|\.\w)(/?)", named, body.decode()
    )
    return status, text.encode(), content_type
