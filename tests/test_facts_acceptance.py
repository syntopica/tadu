import json
from pathlib import Path

import pytest
from accept_added import accept_added
from accept_codes import accept_codes
from accept_shown import accept_shown
from accept_statuses import accept_statuses
from git_repo import commit, git, git_repo

from tadu.canonical_fact_text import canonical_fact_text
from tadu.cli import main
from tadu.fact_seal import fact_seal

TRIPWIRE = (
    "(awaiting|pending|waiting for|still expect).{0,80}(letter|report)"
    "|(letter|report).{0,80}(pending|awaited)"
)
SOURCE = ("--source-kind", "document", "--root", "archive", "--path", "letter.txt")
QUOTE = ("--quote", "notified the letter on 14 march")


# one repository driven step by step: the steps share state, so they are not split
def test_facts_acceptance(  # noqa: PLR0915
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path / "repo")
    facts, archive = root / "facts", tmp_path / "archive"
    archive.mkdir()
    (archive / "letter.txt").write_text("The authority notified the letter on 14 March 2026.")

    def verify(fact_id: str, by: str = "owner") -> int:
        return main(["fact", "verify", fact_id, "--by", by, "--dir", str(facts), "--write"])

    def claim(*more: str) -> str:
        return accept_added(root, *SOURCE, *QUOTE, *more)

    def codes() -> list[str]:
        return accept_codes(root, capsys)

    def statuses(*flags: str) -> dict[str, str]:
        return accept_statuses(root, capsys, *flags)

    def status(fact_id: str) -> str:
        return accept_shown(root, capsys, fact_id)[0].split()[1]

    # a collection that scans a report folder, committed
    assert main(["fact", "init", "--dir", str(facts), "--write"]) == 0
    manifest = json.loads((facts / "tadu-facts.json").read_text())
    manifest |= {
        "topics": {"housing": "Housing"},
        "predicates": {"letter-received": {"value": "date"}},
        "evidence_roots": {"archive": str(archive)},
        "scan": ["reports/*.md"],
    }
    (facts / "tadu-facts.json").write_text(json.dumps(manifest, indent=2))
    (root / "reports").mkdir()
    commit(root, {"reports/intro.md": "Intro.\n"}, "collection")
    assert codes() == []

    # add and verify A
    a = claim()
    assert statuses() == {a: "claimed"}
    assert verify(a) == 0
    assert statuses() == {a: "current"}
    commit(root, {}, "verify A")
    assert codes() == []

    # fmt: a verified file in another layout is reported and rewritten, its seal unchanged
    path = facts / "closed" / f"{a}.json"
    canonical = path.read_text()
    path.write_text(json.dumps(json.loads(canonical), indent=8))
    assert codes() == [f"V003:{a}.json"]
    assert main(["fmt", str(root), "--write"]) == 0
    assert path.read_text() == canonical
    assert codes() == []

    # A superseded by B, B by C
    b = claim("--supersedes", a, "--value", "2026-03-20", "--as-of", "2026-03-20")
    assert verify(b) == 0
    c = claim("--supersedes", b, "--value", "2026-03-21", "--as-of", "2026-03-21")
    assert verify(c) == 0
    assert statuses() == {c: "current"}
    assert [status(a), status(b), status(c)] == ["superseded", "superseded", "current"]
    commit(root, {}, "supersede twice")
    assert codes() == []

    # retract C, restore with D
    r = claim("--supersedes", c, "--value", "null", "--as-of", "2026-04-01")
    assert verify(r) == 0
    assert statuses() == {r: "retracted"}
    d = claim("--supersedes", r, "--value", "2026-04-02", "--as-of", "2026-04-02")
    tripwires = f"tripwires={json.dumps([TRIPWIRE])}"
    assert main(["fact", "set", d, tripwires, "--dir", str(facts), "--write"]) == 0
    assert verify(d) == 0
    assert statuses() == {d: "current"}
    assert [status(c), status(r)] == ["superseded", "superseded"]
    commit(root, {}, "retract and restore")
    assert codes() == []

    # reports: a citation of A, of D, a tripwire hit, and the same line allowed
    commit(
        root,
        {
            "reports/old.md": f"The letter is [[fact:{a}]].\n",
            "reports/new.md": f"The letter is [[fact:{d}]].\n",
            "reports/late.md": "The letter is still awaited.\n",
        },
        "reports",
    )
    assert codes() == ["D003:old.md", "D005:late.md"]
    commit(root, {"reports/late.md": f"The letter is awaited. <!-- tadu:allow {d} -->\n"}, "allow")
    assert codes() == ["D003:old.md"]
    commit(root, {"reports/old.md": ""}, "drop the old report")
    assert codes() == []

    # an uncommitted, resealed edit of a committed fact
    kept = (facts / "closed" / f"{d}.json").read_text()
    edited = {**json.loads(kept), "title": "Edited"}
    edited.pop("seal")
    edited["seal"] = fact_seal(edited)
    (facts / "closed" / f"{d}.json").write_text(canonical_fact_text(edited))
    assert codes() == ["V007:tadu-facts.json"]
    git(root, "checkout", "--", ".")
    assert codes() == []

    # a deleted verified fact; its citation and allow marker are unknown with it
    (facts / "closed" / f"{d}.json").unlink()
    assert codes() == ["D001:late.md", "D001:new.md", "V007:tadu-facts.json"]
    git(root, "checkout", "--", ".")
    assert codes() == []

    # an interrupted close: one finding per copy, then the same command finishes it
    e = claim("--subject", "other")
    claimed = (facts / "open" / f"{e}.json").read_text()
    assert verify(e) == 0
    (facts / "open" / f"{e}.json").write_text(claimed)
    assert codes() == [f"V018:{e}.json"] * 2
    assert verify(e) == 0
    assert not (facts / "open" / f"{e}.json").exists()
    assert codes() == []
    commit(root, {}, "verify E")

    # an agent never verifies
    g = claim("--subject", "agent")
    assert verify(g, by="agent:claude") == 1
    assert statuses() == {d: "current", e: "current", g: "claimed"}
    assert (
        main(["fact", "drop", g, "--resolution", "not needed", "--dir", str(facts), "--write"]) == 0
    )

    # two successors of E: the first verifies, the second is refused
    first = claim("--supersedes", e, "--subject", "other", "--as-of", "2026-05-01")
    second = claim("--supersedes", e, "--subject", "other", "--as-of", "2026-05-02")
    assert verify(first) == 0
    assert verify(second) == 1
    assert statuses() == {d: "current", first: "current", second: "claimed"}
    assert codes() == []
