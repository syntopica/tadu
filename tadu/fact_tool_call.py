"""Run one MCP fact tool call."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.captured_run import captured_run
from tadu.fact_tool_argv import fact_tool_argv
from tadu.operation_lock import OPERATION_LOCK

if TYPE_CHECKING:
    from tadu.operation_host import OperationHost


def fact_tool_call(name: str, arguments: object, host: OperationHost) -> dict[str, object]:
    """The `tools/call` result of `fact_list` or `fact_show`: the output and errors as text.

    Wrong arguments are an error result and run nothing; calls take turns (see OPERATION_LOCK).
    """
    argv = fact_tool_argv(name, arguments)
    if isinstance(argv, str):
        code, out, err = 2, "", argv
    else:
        with OPERATION_LOCK:
            code, out, err = captured_run(host.main, argv)
    return {
        "content": [{"type": "text", "text": (out + err).strip() or "Nothing found."}],
        "isError": code != 0,
    }
