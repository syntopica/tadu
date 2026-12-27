"""The operations that set up or rewrite a whole backlog."""

from __future__ import annotations

from dataclasses import replace

from tadu.instruction_file_param import INSTRUCTION_FILE_PARAM
from tadu.operation import Operation
from tadu.param import Param

ADMIN_OPERATIONS = (
    Operation(
        "sync",
        "write the marked rule block into the instruction file",
        (
            replace(INSTRUCTION_FILE_PARAM, exclusive="target"),
            Param(
                "agent",
                "choice",
                "write the agent's own instruction file instead of --file",
                ("gemini", "copilot", "cursor"),
                exclusive="target",
            ),
            Param("adopt_legacy", "flag", "replace an unmarked legacy rule section"),
        ),
        access="admin",
    ),
    Operation(
        "init",
        "start a tadu backlog in a repository without one",
        (
            INSTRUCTION_FILE_PARAM,
            Param(
                "format",
                "choice",
                "2: a task backlog, one JSON file per task (default); 1: TODO.md and TODO_LOG.md "
                "(default where TODO.md is the backlog)",
                ("1", "2"),
            ),
        ),
        access="admin",
    ),
    Operation(
        "archive",
        "move old closed tasks to .tadu/archive/ as .tadu/tadu.json's policy says (format 2)",
        (),
        access="admin",
    ),
    Operation(
        "fmt", "rewrite task files that are not in canonical form (format 2)", (), access="admin"
    ),
    Operation(
        "migrate",
        "turn a TODO.md / TODO_LOG.md backlog into a task backlog (format 2)",
        (
            Param(
                "recover",
                "flag",
                "bring into a migrated backlog what an older migrate lost (IDs, fields, text), "
                "read from git",
            ),
            Param(
                "revision",
                "text",
                "with --recover: the commit that still has TODO.md / TODO_LOG.md "
                "(default: the one before the commit that deleted them)",
                flags=("--from",),
                metavar="REV",
            ),
        ),
        access="admin",
    ),
)
