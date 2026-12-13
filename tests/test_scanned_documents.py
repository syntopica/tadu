from dataclasses import replace
from pathlib import Path

from git_repo import commit, git_repo
from sample_fact_tree import tree

from tadu.scanned_documents import scanned_documents


def test_checkout_and_evidence_root_entries(tmp_path: Path) -> None:
    top = git_repo(tmp_path / "repo")
    commit(top, {"reports/a.md": "x", "reports/old/b.md": "x", "notes.txt": "x"}, "docs")
    archive = tmp_path / "archive"
    for name in ("dossier/r.md", "dossier/old/s.md", "other/t.md"):
        (archive / name).parent.mkdir(parents=True, exist_ok=True)
        (archive / name).write_text("x")
    (tmp_path / "facts").mkdir()
    collection = replace(
        tree(tmp_path / "facts", []),
        evidence_roots={"archive": archive, "gone": tmp_path / "gone"},
        scan=(
            "reports/**/*.md",
            "archive:dossier/**/*.md",
            "gone:**/*.md",
            "ghost:**/*.md",
            "reports/*.md",
        ),
        scan_exclude=("reports/old/**", "archive:dossier/old/**", "dossier/**"),
    )
    assert scanned_documents(top, collection) == (
        (top, Path("reports/a.md")),
        (archive, Path("dossier/r.md")),
    )


def test_a_relative_root_resolves_from_the_collection(tmp_path: Path) -> None:
    top = git_repo(tmp_path / "repo")
    (tmp_path / "facts" / "near").mkdir(parents=True)
    (tmp_path / "facts" / "near" / "n.md").write_text("x")
    collection = replace(
        tree(tmp_path / "facts", []), evidence_roots={"near": Path("near")}, scan=("near:*.md",)
    )
    assert scanned_documents(top, collection) == ((tmp_path / "facts" / "near", Path("n.md")),)
