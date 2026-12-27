"""The read-only MCP tools for facts, outside the operation registry."""

from __future__ import annotations

_REPOSITORY = {
    "type": "string",
    "description": "read only the checkout of this repository: its key or full path",
}
FACT_TOOLS: dict[str, dict[str, object]] = {
    "fact_list": {
        "name": "fact_list",
        "description": "List the verified and claimed facts of the checkout, with status.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "current": {"type": "boolean", "description": "only current facts, no claimed"},
                "stale": {"type": "boolean", "description": "only stale facts"},
                "claimed": {"type": "boolean", "description": "only claimed facts"},
                "topic": {"type": "string", "description": "only this topic"},
                "subject": {"type": "string", "description": "only this subject"},
                "repository": _REPOSITORY,
            },
            "required": [],
            "additionalProperties": False,
        },
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
    "fact_show": {
        "name": "fact_show",
        "description": "Show one fact, its chain and the documents that cite it.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "fact id or unique prefix"},
                "repository": _REPOSITORY,
            },
            "required": ["id"],
            "additionalProperties": False,
        },
        "annotations": {
            "readOnlyHint": True,
            "destructiveHint": False,
            "idempotentHint": True,
            "openWorldHint": False,
        },
    },
}
