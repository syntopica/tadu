"""Cut a plural or -ing/-ed ending off one word."""

from __future__ import annotations

from functools import cache

SUFFIXES = ("ing", "ed", "es", "e", "s")
MIN_STEM = 3


@cache
def word_stem(word: str) -> str:
    """The word without its first matching ending, when at least three letters remain (fixes -> fix).

    Cached: similarity tokenises every title of the backlog, and titles share a small vocabulary.
    """
    if word.endswith("ies") and len(word) > MIN_STEM + 2:
        return f"{word[:-3]}y"  # batteries -> battery
    if word.endswith("ss"):
        return word  # process, as in processes
    cut = next((s for s in SUFFIXES if word.endswith(s) and len(word) - len(s) >= MIN_STEM), "")
    return word[: len(word) - len(cut)]
