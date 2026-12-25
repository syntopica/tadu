"""Run migrate, its completion or its recovery, from parsed arguments."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.finish_leftovers import finish_leftovers
from tadu.is_task_backlog import is_task_backlog
from tadu.plan_backlog_move import plan_backlog_move
from tadu.run_migrate import run_migrate
from tadu.run_move import run_move
from tadu.run_recover import run_recover
from tadu.v1_file_names import V1_FILES

if TYPE_CHECKING:
    import argparse


def migrate_command(args: argparse.Namespace) -> int:
    """Recover, move, finish or migrate, as the repository needs; exit 2 when refused.

    --recover repairs a migrated backlog from git (--from goes only with it); a backlog
    in todo/ moves to .tadu/, as does what is left of one; a task backlog
    with TODO.md or TODO_LOG.md beside it is finished; any other repository is migrated.
    """
    root = Path(args.path)
    if args.recover:
        return run_recover(args.path, args.revision, write=args.write)
    if args.revision is not None:
        print("tadu migrate: --from goes with --recover", file=sys.stderr)
        return 2
    markdown = any((root / name).is_file() for name in V1_FILES)
    plan = plan_backlog_move(root)
    if plan:
        code = run_move(root, plan, write=args.write)
        if code or not args.write or not markdown:
            return code
    finish = markdown and is_task_backlog(root)
    return finish_leftovers(root, write=args.write) if finish else run_migrate(args)
