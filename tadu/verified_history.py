"""The first verified version of every fact id a collection's history holds."""

from __future__ import annotations

from typing import TYPE_CHECKING

from tadu.git_object_reader import GitObjectReader
from tadu.history_facts import HistoryFacts
from tadu.run_git import run_git
from tadu.verified_version import VerifiedVersion

if TYPE_CHECKING:
    from pathlib import Path

_VERIFIED = "verified"


def verified_history(
    top: Path, collection_dir: str
) -> tuple[dict[str, VerifiedVersion], tuple[tuple[str, str, bytes | None], ...]]:
    """First verified version per id, then every later (commit, id, normal form or None) seen.

    Walks the commits from `HEAD` that touch `collection_dir` (from `top`, POSIX), parents first.
    An id is looked for at a commit only when that commit descends from the one that first
    verified it, so an id living on another branch is not read as deleted. `--full-history` keeps
    the merges that took a branch's change away. HistoryError when git fails.
    """
    spec = ("log", "--reverse", "--topo-order", "--full-history", "--parents", "--format=%H %P")
    log = run_git(top, (*spec, "HEAD", "--", collection_dir))
    rows = [row.split() for row in log.splitlines()]
    if not rows:
        return {}, ()
    first: dict[str, VerifiedVersion] = {}
    later: list[tuple[str, str, bytes | None]] = []
    known: dict[str, frozenset[str]] = {}
    with GitObjectReader(top) as reader:
        facts = HistoryFacts(reader, collection_dir, len(rows[0][0]) // 2)
        for commit, *parents in rows:
            held = frozenset().union(*(known.get(parent, frozenset()) for parent in parents))
            here = facts.at(commit)
            for fact_id, (state, form) in here.items():
                if fact_id not in first and state == _VERIFIED:
                    # keys: guarded by `fact_id not in first`
                    first[fact_id] = VerifiedVersion(fact_id, commit, form)
                elif fact_id in first and (fact_id in held or state == _VERIFIED):
                    later.append((commit, fact_id, form))
            # held keeps ids deleted here: a later commit that lacks them is another observation
            later += [(commit, fact_id, None) for fact_id in sorted(held - here.keys())]
            # keys: each commit is listed once
            known[commit] = held | (here.keys() & first.keys())
    return first, tuple(later)
