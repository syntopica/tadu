"""The archive command."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.apply_archive_moves import apply_archive_moves
from tadu.archive_moves import archive_moves
from tadu.archive_policy_problems import archive_policy_problems
from tadu.copied_task_files import copied_task_files
from tadu.counted import counted
from tadu.read_todo_config import read_todo_config
from tadu.task_backlog_dir import task_backlog_dir
from tadu.task_command_error import TaskCommandError
from tadu.task_file_error import TaskFileError
from tadu.valid_task_files import valid_task_files

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_archive(args: argparse.Namespace, today: date) -> int:
    """Move old closed tasks to archive/ as .tadu/tadu.json's policy says; files move unchanged.

    Without a policy nothing moves: a small project keeps only open/ and closed/. Exit 2 for a
    policy doctor rejects (C002); a task file it rejects (J003), and a task with
    several files (J007), stay where they are.
    """
    try:
        todo = task_backlog_dir(args.path)
        config = read_todo_config(todo)
    except (TaskCommandError, TaskFileError) as error:
        print(f"tadu archive: {error}", file=sys.stderr)
        return 2
    policy = config.get("archive")
    problems = archive_policy_problems(policy) if "archive" in config else ()
    if problems:
        print(f"tadu archive: .tadu/tadu.json: {'; '.join(problems)}", file=sys.stderr)
        return 2
    if not isinstance(policy, dict):
        print("tadu archive: no archive policy in .tadu/tadu.json; closed tasks stay in closed/")
        return 0
    moves = archive_moves(valid_task_files(todo), todo, policy, today)
    for name in sorted(copied_task_files(todo)):
        message = f"tadu archive: {name}: in several folders (doctor's J007); left where it is"
        print(message, file=sys.stderr)
    for source, target in moves:
        print(f"{source.relative_to(todo).as_posix()} -> {target.relative_to(todo).as_posix()}")
    print(
        f"tadu archive: {counted(len(moves), 'move')}"
        + ("" if args.write else " (dry run: add --write)")
    )
    if args.write:
        apply_archive_moves(todo, moves)
    return 0
