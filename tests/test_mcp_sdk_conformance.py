"""`tadu mcp` as the official MCP SDK's client sees it.

tadu serves MCP by hand (no dependency, ~4x faster to start than on the SDK); the SDK's
client is the referee that it speaks the protocol.
"""

import asyncio
from pathlib import Path

from board_workspace import board_workspace


def test_the_sdk_client_speaks_with_tadu(tmp_path: Path) -> None:
    # Imported here: the SDK takes most of a second to load, and every test process loads this file.
    from mcp_sdk_session import session_with_tadu  # noqa: PLC0415

    board_workspace(tmp_path)
    seen = asyncio.run(session_with_tadu(tmp_path / "shop"))
    assert seen["server"] == "tadu"
    assert seen["protocol"] == "2025-11-25"
    assert seen["instructions"] is True
    tools = seen["tools"]
    assert isinstance(tools, list)
    assert {"next", "inbox", "urgent", "list", "show"} <= set(tools)
    assert not {"add", "mark", "close"} & set(tools)  # changes need --allow write
    read_only = seen["read_only"]
    assert isinstance(read_only, dict)
    assert set(read_only.values()) == {True}
    listed = seen["listed"]
    assert isinstance(listed, tuple)
    assert listed[0] is False
    assert "<script>alert(1)</script>" in listed[1]
    assert seen["wrong"] == (True, "unknown arguments: no_such_argument")
    assert seen["unknown"] == (-32602, "Unknown tool")
