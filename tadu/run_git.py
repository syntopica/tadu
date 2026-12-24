"""Run one git command to completion."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_process import git_process
from tadu.history_error import HistoryError

if TYPE_CHECKING:
    from collections.abc import Mapping
    from pathlib import Path


def run_git(
    root: Path,
    args: tuple[str, ...],
    data: str = "",
    *,
    env: Mapping[str, str] | None = None,
) -> str:
    """Git's standard output for `args` in `root`, given `data` on standard input.

    `env` adds to the environment. HistoryError when git fails, with the first line it
    printed that is no warning, without its `fatal: `.
    """
    with git_process(root, args, env=env) as process:
        out, err = process.communicate(data.encode())
    if process.returncode:
        lines = err.decode(errors="replace").strip().splitlines()
        said = [line for line in lines if not line.startswith("warning: ")]
        msg = said[0].removeprefix("fatal: ") if said else f"git {args[0]} failed"
        raise HistoryError(msg)
    return out.decode(errors="replace")
