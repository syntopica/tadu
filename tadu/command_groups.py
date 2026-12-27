"""What `tadu --help` says of each command, in the groups of docs/commands.md."""

from __future__ import annotations

COMMAND_GROUPS = {
    "Set up": {
        "init": "start a backlog in this repository",
        "sync": "write the rule block coding agents read",
        "migrate": "turn a TODO.md backlog into task files",
    },
    "Read": {
        "list": "items as lines or JSON, with filters",
        "show": "one item by its key",
        "next": "tasks an agent can do now without a person",
        "inbox": "what waits on a person",
        "urgent": "urgent or high priority items, and items due soon",
        "ready": "open items nothing blocks or defers",
        "changes": "what changed in a range of days",
        "prime": "a short briefing for an agent",
        "similar": "items like a text, to check before adding one",
        "feed": "recently closed items as JSON",
    },
    "Write": {
        "add": "add an item",
        "mark": "set an open item's state or fields",
        "set": "change any field of a task",
        "claim": "take an item and start it",
        "close": "close an item with its evidence",
        "reopen": "bring a closed task back",
        "move": "move open tasks to another repository",
    },
    "Sources and records": {
        "adopt": "link a source, such as a mail, to a task",
        "settle": "complete the sources whose tasks are done",
        "release": "stop following a source",
        "fact": "facts with their sources, verified by people",
        "check": "what was looked for, and what came out",
        "finding": "conclusions and the facts they rest on",
        "assessment": "what models think of a fact or finding",
    },
    "Maintain": {
        "doctor": "check a backlog; run it on every commit",
        "archive": "move old closed tasks out of the way",
        "fmt": "rewrite task files in their canonical form",
    },
    "Integrate": {
        "board": "a kanban page in the browser",
        "mcp": "serve the backlog as MCP tools",
        "hook": "hooks for Claude Code and Codex",
    },
}
