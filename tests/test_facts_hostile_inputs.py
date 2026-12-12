import json
from pathlib import Path

import pytest
from git_repo import git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.canonical_fact_text import canonical_fact_text
from tadu.cli import main

SOURCE: dict[str, object] = {
    "kind": "document",
    "root": "r",
    "path": "p.txt",
    "sha256": "a" * 64,
    "quote": "q",
    "checks": {"hash": "ok", "quote": "found"},
}


def loop(tmp_path: Path) -> Path:
    one, two = tmp_path / "one", tmp_path / "two"
    one.symlink_to(two)
    two.symlink_to(one)
    return one


def collection(tmp_path: Path, roots: dict[str, str], source: dict[str, object] = SOURCE) -> Path:
    root = git_repo(tmp_path / "repo")
    facts = root / "facts"
    (facts / "open").mkdir(parents=True)
    manifest = {**MANIFEST, "scan": ["docs/*.md"], "evidence_roots": roots}
    (facts / "tadu-facts.json").write_text(json.dumps(manifest))
    text = canonical_fact_text(sealed_fact(A, sources=[source]))
    (facts / "open" / f"{A}.json").write_text(text)
    return root


@pytest.mark.parametrize(
    "bad", ["~nosuchuser_tadu/x", "a\0b", "", "   "], ids=["user", "nul", "empty", "blank"]
)
def test_a_bad_evidence_root_is_k001_not_a_traceback(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], bad: str
) -> None:
    root = collection(tmp_path, {"r": bad})
    assert main(["doctor", str(root)]) == 1
    assert "error K001 evidence_roots.r: " in capsys.readouterr().out


def test_a_symlink_loop_as_the_evidence_root_is_a_finding(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = collection(tmp_path, {"r": str(loop(tmp_path))})
    main(["doctor", str(root)])
    assert "V009" in capsys.readouterr().out
    main(["fact", "check", A, "--dir", str(root / "facts")])
    assert "code=V009" in capsys.readouterr().out


def test_a_symlink_loop_in_the_evidence_path_is_a_finding(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    archive = tmp_path / "archive"
    archive.mkdir()
    (archive / "p.txt").symlink_to(archive / "q")
    (archive / "q").symlink_to(archive / "p.txt")
    root = collection(tmp_path, {"r": str(archive)})
    main(["doctor", str(root)])
    out = capsys.readouterr().out
    assert "V009" in out or "V020" in out
    main(["fact", "check", A, "--dir", str(root / "facts")])
    assert "code=V0" in capsys.readouterr().out


def test_a_symlink_loop_among_the_scanned_documents_is_d006(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = collection(tmp_path, {"r": str(tmp_path)})
    (root / "docs").mkdir()
    (root / "docs/a.md").symlink_to(root / "docs/b.md")
    (root / "docs/b.md").symlink_to(root / "docs/a.md")
    main(["doctor", str(root)])
    lines = [x for x in capsys.readouterr().out.splitlines() if "D006" in x]
    assert len(lines) == 2
    assert all("unreadable, skipped" in x for x in lines)


def test_a_huge_repeat_count_in_a_committed_tripwire_is_v021(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path / "repo")
    (root / "facts/open").mkdir(parents=True)
    (root / "facts/tadu-facts.json").write_text(json.dumps({**MANIFEST, "scan": ["docs/*.md"]}))
    text = canonical_fact_text(sealed_fact(A, tripwires=["a{99999999999}"]))
    (root / f"facts/open/{A}.json").write_text(text)
    (root / "docs").mkdir()
    (root / "docs/x.md").write_text("aaa\n")
    assert main(["doctor", str(root)]) == 1
    assert "error V021 tripwires[0]" in capsys.readouterr().out
