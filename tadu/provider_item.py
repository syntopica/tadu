"""One source, as its provider described it."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ProviderItem:
    """`title` and `parts` are untrusted text: print them only through `shown_text`."""

    id: str
    state: str
    revision: str | None
    title: str | None
    parts: tuple[str, ...]
