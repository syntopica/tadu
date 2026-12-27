"""The prime command: a short briefing an agent reads before it works the backlog."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.args_scope import args_scope
from tadu.attention_scope import attention_scope
from tadu.is_task_backlog import is_task_backlog
from tadu.prime_briefing import prime_briefing
from tadu.prime_fact_lines import prime_fact_lines
from tadu.print_problems import print_problems
from tadu.scope_checkouts import scope_checkouts
from tadu.scope_roots import scope_roots
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    import argparse
    from datetime import date


def run_prime(args: argparse.Namespace, today: date) -> int:
    """Print the open counts, the first tasks `next` gives, and the workflow's commands."""
    try:
        cards, problems, person = attention_scope(args, today)
    except WorkspaceError as error:
        print(f"tadu prime: {error}", file=sys.stderr)
        return 2
    tasks = any(is_task_backlog(root) for root in scope_roots(args_scope(args)).values())
    print(prime_briefing(cards, person, today, scope=args_scope(args), tasks=tasks))
    for line in prime_fact_lines(scope_checkouts(args_scope(args)), today):
        print(line)
    print_problems("prime", problems)
    return 0
