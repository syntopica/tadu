"""Run migrate, its completion or its recovery, from parsed arguments."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import TYPE_CHECKING

from tadu.checked_move import checked_move
from tadu.finish_leftovers import finish_leftovers
from tadu.is_task_backlog import is_task_backlog
from tadu.migration_files import migration_files
from tadu.plan_backlog_move import plan_backlog_move
from tadu.run_migrate import run_migrate
from tadu.run_recover import run_recover

if TYPE_CHECKING:
    import argparse


def migrate_command(args: argparse.Namespace) -> int:
    """Recover, move, finish or migrate, as the repository needs; exit 2 when refused.

    --recover repairs a migrated backlog from git (--from goes only with it); a backlog
    in todo/ moves to .tadu/, as does what is left of one; a task backlog with format 1 files
    beside it is finished; any other repository is migrated. When a backlog both moves and is
    finished, nothing moves unless the second step can be done.
    """
    root = Path(args.path)
    if args.recover:
        return run_recover(args.path, args.revision, write=args.write)
    if args.revision is not None:
        print("tadu migrate: --from goes with --recover", file=sys.stderr)
        return 2
    markdown = bool(migration_files(root))
    plan = plan_backlog_move(root)
    code = checked_move(root, plan, leftovers=markdown, write=args.write) if plan else 0
    if code or (plan and not markdown):
        return code
    finish = markdown and is_task_backlog(root)
    return finish_leftovers(root, write=args.write) if finish else run_migrate(args)
