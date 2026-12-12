import json
from dataclasses import dataclass
from pathlib import Path

from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B, C, D
from sealed_fact import sealed_fact

from tadu.canonical_fact_text import canonical_fact_text

E = "f-eeeeeeee-0000-4000-8000-000000000005"
F = "f-ffffffff-0000-4000-8000-000000000006"


@dataclass(frozen=True)
class HistoryRepo:
    root: Path
    first: str
    edit: str
    last: str


def fact_file(fact_id: str, folder: str = "closed", **change: object) -> dict[str, str]:
    text = canonical_fact_text(sealed_fact(fact_id, subject=fact_id[-3:], **change))
    return {f"facts/{folder}/{fact_id}.json": text}


def fact_history_repo(root: Path) -> HistoryRepo:
    """Facts A-E verified; B edited then reverted; C deleted; D reopened; A edited and F added uncommitted."""
    git_repo(root)
    base = {"facts/tadu-facts.json": json.dumps(MANIFEST)}
    for fact_id in (A, B, C, D, E):
        base |= fact_file(fact_id)
    first = commit(root, base, "verify")
    edit = commit(root, fact_file(B, title="Edited"), "edit B")
    reopen = {f"facts/closed/{D}.json": ""} | fact_file(D, "open", state="claimed")
    reopen[f"facts/closed/{C}.json"] = ""
    reopen |= fact_file(B)
    last = commit(root, reopen, "revert B, delete C, reopen D")
    (root / f"facts/closed/{A}.json").write_text(
        canonical_fact_text(sealed_fact(A, subject=A[-3:], title="Edited")), encoding="utf-8"
    )
    (root / f"facts/closed/{F}.json").write_text(
        canonical_fact_text(sealed_fact(F, subject=F[-3:])), encoding="utf-8"
    )
    return HistoryRepo(root, first, edit, last)
