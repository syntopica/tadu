"""The category a tadu v1 item names in its **Category:** prefix."""

from __future__ import annotations

from tadu.category_prefix_pattern import CATEGORY_PREFIX_PATTERN
from tadu.name_slug import name_slug


def title_category(title: str) -> str | None:
    """The prefix as a slug (**CI portability:** gives ci-portability), or None without one."""
    match = CATEGORY_PREFIX_PATTERN.match(title)
    if match is None:
        return None
    return name_slug(match.group(0)[2:-4]) or None
