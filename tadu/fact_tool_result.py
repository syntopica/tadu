"""One MCP `tools/call` result of a fact tool."""

from __future__ import annotations


def fact_tool_result(code: int, text: str) -> dict[str, object]:
    """The text as content, an error when `code` is not 0."""
    return {"content": [{"type": "text", "text": text or "Nothing found."}], "isError": code != 0}
