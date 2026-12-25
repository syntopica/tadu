"""Link a source to a task: every check first, then the task, then the link."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.active_link import active_link
from tadu.adopt_backlog import adopt_backlog
from tadu.adopt_refusal import adopt_refusal
from tadu.adoptable_item import adoptable_item
from tadu.adopted_source_warning import adopted_source_warning
from tadu.adopted_task import adopted_task
from tadu.linked_task import LinkedTask
from tadu.print_source import print_source
from tadu.publish_adoption import publish_adoption
from tadu.readable_source_links import readable_source_links
from tadu.refuse_closed_on_remote import refuse_closed_on_remote
from tadu.require_git_identity import require_git_identity
from tadu.save_task import save_task
from tadu.similar_task_lines import similar_task_lines
from tadu.source_scope import source_scope
from tadu.split_source import split_source
from tadu.task_command_error import TaskCommandError
from tadu.todo_folder import todo_folder
from tadu.write_adopted_task import write_adopted_task

if TYPE_CHECKING:
    import argparse
    from datetime import date


def adopt_source(args: argparse.Namespace, today: date) -> int:
    """Exit status of `tadu adopt`; a refusal before the first write is raised."""
    workspace, tip, local, providers = source_scope(args)
    refusal = adopt_refusal(args, workspace, local, providers)
    if refusal is not None:
        raise TaskCommandError(refusal)
    name, source_id = split_source(args.source)
    entry = next(e for e in workspace.repositories if e.key == args.repository)
    root = adopt_backlog(local.paths[entry.key], entry)
    require_git_identity(tip.root)
    link = active_link(readable_source_links(tip), args.source)
    task, old, _ = adopted_task(args, today, todo_folder(root), link)
    # this checkout may be behind: a task closed elsewhere would let settle complete the source
    refuse_closed_on_remote(args, workspace, local, str(task["id"]))
    provider = providers[name]
    item = adoptable_item(provider, source_id)
    path = save_task(todo_folder(root), task, old, write=False)
    if args.task is None:
        for line in similar_task_lines(root, args.title):
            print(line, file=sys.stderr)
    outcome: dict[str, object] = {"repository": entry.key, "task": task["id"], "path": path}
    if not args.write:
        print_source(args.source, item, outcome | {"written": False}, as_json=args.json)
        if not args.json:
            print("tadu adopt: dry run: add --write to write the task and publish its link")
        return 0
    task_id, mark, path = write_adopted_task(args, today, root, link)
    linked = LinkedTask(entry.key, task_id, mark)
    if not publish_adoption(args, linked, path, str(item.revision)):
        return 2
    outcome |= {"task": task_id, "path": path, "written": True}
    print_source(args.source, item, outcome, as_json=args.json)
    warning = adopted_source_warning(provider, source_id)
    if warning is not None:
        print(f"tadu adopt: {warning}", file=sys.stderr)
    return 0
