"""The command line of one `fact_list` call."""

from __future__ import annotations

_FLAGS = ("current", "stale", "claimed")
_TEXTS = ("topic", "subject")


def fact_list_argv(arguments: dict[object, object], top: str) -> list[str] | str:
    """`fact list` in the checkout `top`, ignoring config files, with the flags and values asked for, or a sentence saying what is wrong."""
    unknown = sorted(str(key) for key in set(arguments) - {*_FLAGS, *_TEXTS})
    if unknown:
        return f"unknown arguments: {', '.join(unknown)}"
    argv = ["fact", "--no-config", "list", f"--dir={top}"]
    for key, value in arguments.items():
        if key in _FLAGS and not isinstance(value, bool):
            return f"{key} must be a boolean"
        if key in _TEXTS and not isinstance(value, str):
            return f"{key} must be a string"
        if key in _FLAGS and value:
            argv.append(f"--{key}")
        if key in _TEXTS:
            argv.append(f"--{key}={value}")
    return argv
