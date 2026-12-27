"""Find the repository root a tadu write command names."""

from __future__ import annotations

from tadu.after_config_options import after_config_options

ROOT_FIRST = ("close", "add", "mark", "archive", "fmt", "migrate")
ROOT_OPTION = ("set", "claim", "reopen", "move")


def command_root_word(words: list[str]) -> str | None:
    """The root a `tadu` write command names in its words, or None.

    That is the positional root after close, add, mark, archive, fmt or migrate, or the --root value of
    set, claim, reopen or move. None means the command works in the current directory.
    """
    for index, word in enumerate(words):
        named = after_config_options(words[index + 1 :]) if word == "tadu" else []
        if not named:
            continue
        command, rest = named[0], after_config_options(named[1:])
        if command in ROOT_FIRST and rest and not rest[0].startswith("-"):
            return rest[0]
        if command in ROOT_OPTION and "--root" in rest[:-1]:
            return rest[rest.index("--root") + 1]
    return None
