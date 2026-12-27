"""Split a tadu v1 Markdown backlog into its top-level items."""

from __future__ import annotations

from tadu.v1_layout import v1_layout


def v1_item_blocks(
    name: str, lines: list[str]
) -> tuple[tuple[tuple[str, ...], str | None, tuple[str, ...]], ...]:
    """Each unfenced top-level item's lines, its `##` section and its prose (see v1_layout)."""
    return tuple(
        (block, section, prose) for _, block, section, prose in v1_layout(name, lines).items
    )
