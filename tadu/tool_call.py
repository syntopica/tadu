"""Whether a tool call, of MCP or the board, is running."""

from __future__ import annotations

from contextvars import ContextVar

# Set by run_operation. A command that could reach further than the server's scope, such as
# `tadu move --to DIR`, or use the network, checks it: the person at a command line may name
# any directory, and a client of the server may not.
TOOL_CALL: ContextVar[bool] = ContextVar("TOOL_CALL", default=False)
