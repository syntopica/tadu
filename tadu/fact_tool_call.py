"""Run one MCP fact tool call."""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING, cast

from tadu.captured_run import captured_run
from tadu.checkout_has_facts import checkout_has_facts
from tadu.fact_tool_argv import fact_tool_argv
from tadu.fact_tool_merge import fact_tool_merge
from tadu.fact_tool_result import fact_tool_result
from tadu.operation_lock import OPERATION_LOCK
from tadu.scope import Scope
from tadu.scope_checkouts import scope_checkouts
from tadu.scope_root import scope_root
from tadu.workspace_error import WorkspaceError

if TYPE_CHECKING:
    from tadu.operation_host import OperationHost


def fact_tool_call(name: str, arguments: object, host: OperationHost) -> dict[str, object]:
    """The `tools/call` result of `fact_list` or `fact_show` over the checkouts of the scope.

    Each checkout that holds a collection, sorted, runs the command with `--dir` set to it, whatever the working
    directory; `repository` keeps to the checkout of one. Wrong arguments are an error result and run nothing; calls take turns (see
    OPERATION_LOCK).
    """
    scope = host.scope
    if isinstance(arguments, dict) and isinstance(arguments.get("repository"), str):
        try:
            root = scope_root(replace(scope, repository=arguments["repository"]))[1]
        except WorkspaceError as error:
            return fact_tool_result(2, str(error))
        scope = Scope((str(root),))
        arguments = {key: value for key, value in arguments.items() if key != "repository"}
    wrong = fact_tool_argv(name, arguments, ".")
    tops = sorted(top for top in scope_checkouts(scope) if checkout_has_facts(top))
    if isinstance(wrong, str) or not tops:
        return fact_tool_result(
            2, wrong if isinstance(wrong, str) else "no fact collection in scope"
        )
    runs = []
    for top in tops:
        # the arguments passed the check above, so this is a list for any `top`
        argv = cast("list[str]", fact_tool_argv(name, arguments, str(top)))
        with OPERATION_LOCK:
            code, out, err = captured_run(host.main, argv)
        runs.append((code, (out + err).strip()))
    return fact_tool_merge(name, tops, runs)
