"""Run one MCP fact tool call."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.captured_run import captured_run
from tadu.fact_tool_argv import fact_tool_argv
from tadu.fact_tool_merge import fact_tool_merge
from tadu.fact_tool_result import fact_tool_result
from tadu.operation_lock import OPERATION_LOCK
from tadu.scope_checkouts import scope_checkouts

if TYPE_CHECKING:
    from tadu.operation_host import OperationHost


def fact_tool_call(name: str, arguments: object, host: OperationHost) -> dict[str, object]:
    """The `tools/call` result of `fact_list` or `fact_show` over the checkouts of the scope.

    Each checkout, sorted, runs the command with `--dir` set to it, whatever the working
    directory. Wrong arguments are an error result and run nothing; calls take turns (see
    OPERATION_LOCK).
    """
    wrong = fact_tool_argv(name, arguments, ".")
    tops = sorted(scope_checkouts(host.scope))
    if isinstance(wrong, str) or not tops:
        return fact_tool_result(2, wrong if isinstance(wrong, str) else "no git checkout in scope")
    runs = []
    for top in tops:
        argv = fact_tool_argv(name, arguments, str(top))
        with OPERATION_LOCK:
            code, out, err = captured_run(host.main, argv)  # type: ignore[arg-type]
        runs.append((code, (out + err).strip()))
    return fact_tool_merge(name, tops, runs)
