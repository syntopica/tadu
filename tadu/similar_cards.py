"""Find the cards most like a piece of text."""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from tadu.bm25_scores import bm25_scores
from tadu.title_words import title_words

if TYPE_CHECKING:
    from tadu.card import Card


def similar_cards(
    cards: tuple[Card, ...], text: str, limit: int, *, min_overlap: float = 0.0
) -> tuple[tuple[float, Card], ...]:
    """The best `limit` cards by BM25 over title (twice), category and labels.

    Each comes with the share of words it has in common with the text (0 to 1), which reads
    the same across queries, unlike the BM25 score.
    """
    query = title_words(text)
    titles = tuple(title_words(card.item.title) for card in cards)
    documents = tuple(
        titles[index] * 2
        + title_words(f"{c.item.extras.category or ''} {' '.join(c.item.fields.labels)}")
        for index, c in enumerate(cards)
    )
    ranked = sorted(
        ((score, index) for index, score in enumerate(bm25_scores(query, documents)) if score > 0),
        key=lambda pair: -pair[0],
    )
    asked = set(query)
    results: list[tuple[float, Card]] = []
    for _, index in ranked:
        if len(results) >= limit:
            break
        words = set(titles[index])
        overlap = (
            len(asked & words) / math.sqrt(len(asked) * len(words)) if asked and words else 0.0
        )
        if overlap >= min_overlap:
            results.append((overlap, cards[index]))
    return tuple(results)
