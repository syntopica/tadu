"""The fact manifests the history of a checkout deleted."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.cache_directory import cache_directory
from tadu.fact_layout import FACT_MANIFEST
from tadu.is_ancestor_commit import is_ancestor_commit
from tadu.item_cache_file import item_cache_file
from tadu.mark_cache_used import mark_cache_used
from tadu.read_item_cache import read_item_cache
from tadu.run_git import run_git
from tadu.write_item_cache import write_item_cache

if TYPE_CHECKING:
    from pathlib import Path

# -m: a merge can delete too, and git shows its changes only when asked
_SPEC = ("log", "-z", "-m", "--full-history", "--diff-filter=D", "--no-renames", "--name-only")


def deleted_manifest_names(top: Path) -> tuple[str, ...]:
    """The paths below `top` of every manifest a commit up to `HEAD` removed, sorted.

    Git compares the trees of every commit to find them, a second in a long history, so the
    answer is cached with its commit and the next run walks only the commits since. A `HEAD` that
    does not descend from that commit (a rebase, another branch) walks everything again.
    HistoryError when git fails.
    """
    head = run_git(top, ("rev-parse", "HEAD")).strip()
    directory = cache_directory()
    cache_path = item_cache_file(directory, "deletions", top, top) if directory else None
    known: dict[str, object] = read_item_cache(cache_path) if cache_path else {}
    seen, names = known.get("head"), known.get("names")
    since: tuple[str, ...] = ()
    found: set[str] = set()
    if isinstance(seen, list) and isinstance(names, list) and len(seen) == 1:
        if cache_path is not None and seen == [head]:
            mark_cache_used(cache_path)
            return tuple(str(name) for name in names)
        if is_ancestor_commit(top, str(seen[0]), head):
            since, found = (f"^{seen[0]}",), {str(name) for name in names}
    said = run_git(
        top,
        (*_SPEC, "--relative", "--format=", head, *since, "--", f":(glob)**/{FACT_MANIFEST}"),
    )
    found |= {name for name in said.split("\0") if name}
    if cache_path is not None:
        write_item_cache(cache_path, {"head": [head], "names": sorted(found)})
    return tuple(sorted(found))
