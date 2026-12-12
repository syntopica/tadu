"""The command line of one MCP fact tool call."""

from __future__ import annotations

from tadu.fact_list_argv import fact_list_argv
from tadu.fact_show_argv import fact_show_argv


def fact_tool_argv(name: str, arguments: object, top: str) -> list[str] | str:
    """The `tadu` arguments for the call in the checkout `top`, or a sentence saying what is wrong with them."""
    if not isinstance(arguments, dict):
        return "arguments must be an object"
    return fact_show_argv(arguments, top) if name == "fact_show" else fact_list_argv(arguments, top)
