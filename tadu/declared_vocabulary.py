"""The names a task backlog's configuration declares for the keys doctor checks."""

from __future__ import annotations

from tadu.config_names import config_names
from tadu.task_defaults import DEFAULT_TASK_TYPES, UNKNOWN_CATEGORY, UNKNOWN_TYPE


def declared_vocabulary(config: dict[str, object]) -> dict[str, frozenset[str]]:
    """The accepted values by task key; a key nothing can be checked against is left out.

    That is every key when tadu.json could not be read (an empty config), and the category when
    none is declared: its own finding says so, and every task would repeat it.
    """
    if not config:
        return {}
    categories = config_names(config, "categories")
    types = config_names(config, "types") or frozenset(DEFAULT_TASK_TYPES)
    return {
        **({"category": categories | {UNKNOWN_CATEGORY}} if categories else {}),
        "type": types | {UNKNOWN_TYPE},
        "milestone": config_names(config, "milestones"),
    }
