"""The runner module of each `tadu fact` subcommand."""

from __future__ import annotations

FACT_COMMANDS: dict[str, str] = {
    "init": "run_fact_init",
    "add": "run_fact_add",
    "source": "run_fact_source",
    "set": "run_fact_set",
    "check": "run_fact_check",
    "verify": "run_fact_verify",
    "refute": "run_fact_close",
    "drop": "run_fact_close",
    "list": "run_fact_list",
    "show": "run_fact_show",
    "cite": "run_fact_cite",
}
