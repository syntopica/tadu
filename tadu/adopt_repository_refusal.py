"""Why `tadu adopt` cannot write in the repository it was given."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.access_allows import access_allows

if TYPE_CHECKING:
    from tadu.local_config import LocalConfig
    from tadu.workspace import Workspace


def adopt_repository_refusal(key: str, workspace: Workspace, local: LocalConfig) -> str | None:
    """The reason, or None: the workspace has it, gives write access and it is checked out."""
    entry = next((e for e in workspace.repositories if e.key == key), None)
    if entry is None:
        return f"{key} is not a repository of the workspace"
    if not access_allows(entry.access, "write"):
        return f"repository {key} allows {entry.access} only, and this needs write"
    if key not in local.paths:
        return f"repository {key}: no checkout here; add it to [paths] of the local file"
    return None
