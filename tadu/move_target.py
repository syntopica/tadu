"""The backlog directory `tadu move --to` names."""

from __future__ import annotations

import argparse

from tadu.target_path import target_path
from tadu.tool_call import TOOL_CALL
from tadu.workspace_error import WorkspaceError


def move_target(args: argparse.Namespace) -> str:
    """`--to` as a directory; with a workspace or for a tool call, a repository of the scope.

    Then its `access` must allow writing, as that of the repository the tasks leave (see
    settle_target). WorkspaceError when the scope has no such repository, or it is read only.
    """
    if args.workspace is None and not TOOL_CALL.get():
        return str(args.to)
    scope = argparse.Namespace(paths=args.paths, workspace=args.workspace, repository=args.to)
    try:
        return target_path(scope, "write")
    except WorkspaceError as error:
        raise WorkspaceError(str(error).replace("--repository", "--to")) from error
