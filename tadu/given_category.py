"""The category a command writes, saying so when it is not spelled as it was given."""

from __future__ import annotations

import sys
from typing import TYPE_CHECKING

from tadu.category_slug import category_slug

if TYPE_CHECKING:
    from pathlib import Path


def given_category(todo: Path, given: str) -> str:
    """The slug of `given`, with a note on stderr when that is another text."""
    slug = category_slug(todo, given)
    if slug != given:
        print(f"tadu: category {given!r} is written as its slug, {slug}", file=sys.stderr)
    return slug
