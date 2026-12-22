"""Say whether a workspace may complete the sources of a provider."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path

    from tadu.provider import Provider


def may_complete(provider: Provider, workspace_root: Path) -> bool:
    """Only one the provider's `auto` lists, compared as resolved paths."""
    return workspace_root.resolve() in {folder.resolve() for folder in provider.auto}
