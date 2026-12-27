"""Skip the config file options at the start of a list of words."""

from __future__ import annotations


def after_config_options(words: list[str]) -> list[str]:
    """The words from the first that is not `--no-config`, `--config=FILE` or `--config FILE`."""
    index = 0
    while index < len(words) and words[index].partition("=")[0] in {"--no-config", "--config"}:
        index += 2 if words[index] == "--config" else 1
    return words[index:]
