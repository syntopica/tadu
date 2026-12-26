"""The words of a title that count for similarity."""

from __future__ import annotations

import re
import unicodedata

from tadu.word_stem import word_stem

STOP_WORDS = frozenset(
    [
        "a",
        "an",
        "the",
        "to",
        "of",
        "in",
        "on",
        "for",
        "and",
        "or",
        "with",
        "from",
        "by",
        "is",
        "are",
        "be",
        "as",
        "at",
        "it",
        "its",
        "this",
        "that",
        "into",
        "we",
        "should",
        "need",
        "todo",
        "our",
        "when",
        "after",
        "before",
    ]
)


WORD = re.compile(r"[^\W_]+")


def title_words(text: str) -> tuple[str, ...]:
    """Lowercase words without stop words, with a plural or -ing/-ed ending cut (fixes -> fix).

    A word is a run of letters and digits of any script; its accents are dropped, as people often
    leave them out.
    """
    plain = text
    if not text.isascii():  # ASCII has no accents, and the loop is slow over a whole backlog
        parts = unicodedata.normalize("NFKD", text)
        plain = "".join(c for c in parts if not unicodedata.combining(c))
    return tuple(
        word_stem(word)
        for word in WORD.findall(plain.casefold())
        if len(word) > 1 and word not in STOP_WORDS  # single letters carry no meaning
    )
