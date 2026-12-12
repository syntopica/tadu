import json
from pathlib import Path

from git_repo import git_repo
from sample_fact_tree import A, B, C, D, fact

MANIFEST = {
    "tadu": 2,
    "record": "fact",
    "topics": {"housing": "Housing", "tax": "Tax"},
    "predicates": {"letter-received": {"value": "date"}},
    "scan": ["reports/*.md"],
}
CLAIMED = "f-dddddddd-0000-4000-8000-000000000005"


def sample_fact_repo(root: Path) -> Path:
    """A repository with a chain A <- B, a retraction C, a stale D, a claimed fact and reports."""
    git_repo(root)
    collection = root / "facts"
    for folder in ("open", "closed"):
        (collection / folder).mkdir(parents=True)
    (collection / "tadu-facts.json").write_text(json.dumps(MANIFEST))
    (root / "other").mkdir()
    (root / "other" / "tadu-facts.json").write_text('{"tadu": 2, "bad": 1}')
    facts = [
        fact(A, subject="a", as_of="2026-03-14"),
        fact(B, subject="a", as_of="2026-03-20", value="2026-03-20", supersedes=A),
        fact(C, subject="c", value=None, topic="tax", as_of="2026-04-01"),
        fact(D, subject="d", review_after="2026-01-02", as_of="2026-02-01"),
        fact(
            CLAIMED,
            subject="e",
            state="claimed",
            sources=[{"kind": "attestation", "by": "owner"}],
            as_of="2026-05-01",
        ),
    ]
    for item in facts:
        folder = "open" if item["state"] in ("claimed", "verified") else "closed"
        (collection / folder / f"{item['id']}.json").write_text(json.dumps(item))
    (root / "reports").mkdir()
    lines = ["intro", f"The letter [[fact:{A}]].", f"see [[fact:{B}]]", f"and [[fact:{D[:10]}]]"]
    (root / "reports" / "r.md").write_text("\n".join(lines) + "\n")
    return root
