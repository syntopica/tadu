"""One operation as a tool, as MCP's `tools/list` gives it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.group_rule import group_rule
from tadu.param_property import param_property
from tadu.tool_params import tool_params

if TYPE_CHECKING:
    from tadu.operation import Operation


def operation_tool(operation: Operation) -> dict[str, object]:
    """Name, description, input schema and hints: only admin operations are destructive.

    An argument is required when it is required on its own. A group of which only one may be
    given is said in the description, since model APIs refuse `oneOf` at the top of a schema.
    """
    params = tool_params(operation)
    # keys: each group once, in order
    groups = dict.fromkeys(param.exclusive for param in params if param.exclusive)
    rules = [group_rule(params, group) for group in groups]
    text = operation.describe or operation.help
    return {
        "name": operation.name,
        "description": f"{text.rstrip('.')}. {' '.join(rules)}" if rules else text,
        "inputSchema": {
            "type": "object",
            # keys: argument names are unique within an operation; test_operations checks it.
            "properties": {param.name: param_property(param) for param in params},
            "required": [p.name for p in params if p.required and not p.exclusive],
            "additionalProperties": False,
        },
        "annotations": {
            "readOnlyHint": operation.access == "read",
            "destructiveHint": operation.access == "admin",
            "idempotentHint": operation.access == "read",
            "openWorldHint": False,
        },
    }
