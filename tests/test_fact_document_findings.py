from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from needs_permission_bits import needs_permission_bits
from sample_fact_tree import A, B, C, D, fact, tree

from tadu.build_fact_index import build_fact_index
from tadu.checkout_document_path import checkout_document_path
from tadu.fact_collection import FactCollection
from tadu.fact_document_findings import fact_document_findings
from tadu.fact_index import FactIndex

E = "f-eeeeeeee-0000-4000-8000-000000000005"
F = "f-ffffffff-0000-4000-8000-000000000006"
TODAY = date(2026, 12, 12)
SPEC = (
    "(awaiting|pending|waiting for|still expect).{0,80}(letter|report)"
    "|(letter|report).{0,80}(pending|awaited)"
)
WAITING = "We are still waiting for the authority's letter"
PENDING = "the notice is pending"
SAME_FILE = "docs/same.md"


def collections(tmp_path: Path) -> tuple[FactCollection, FactCollection]:
    one, two = tmp_path / "one", tmp_path / "two"
    one.mkdir(parents=True)
    two.mkdir(parents=True)
    facts = [
        fact(A, tripwires=["never fires: superseded"]),
        fact(B, supersedes=A, tripwires=[SPEC, "notice is pending", "("]),
        fact(C, value=None, subject="y", tripwires=["retracted trip"]),
        fact(D, state="claimed", tripwires=["claimed trip"]),
        fact(E, subject="other", review_after="2026-01-01", tripwires=["stale trip"]),
    ]
    first = replace(
        tree(one, facts),
        manifest=one / "m.json",
        scan=("docs/**/*.md", "both/*.md"),
        scan_exclude=("docs/old/**",),
    )
    other = fact(F, subject="x", tripwires=["other trip"])
    second = replace(tree(two, [other]), manifest=two / "m.json", scan=("other/*.md", "both/*.md"))
    return first, second


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, tuple[FactCollection, ...]]:
    root = git_repo(tmp_path_factory.mktemp("docs"))
    commit(
        root,
        {
            "docs/trip.md": f"{WAITING}.\n{PENDING}\nfine\n",
            "docs/allowed.md": f"{WAITING} <!-- tadu:allow {B} -->\n"
            f"{WAITING} <!-- tadu:allow {E} -->\n",
            "docs/old/x.md": f"{WAITING}\n",
            "docs/frozen.md": f"<!-- tadu:frozen -->  \r\n{WAITING}\n[[fact:{D}]]\n",
            "docs/cites.md": f"[[fact:{A}]]\n[[fact:{C}]]\n[[fact:{D}]]\n[[fact:{E}]]\n"
            "[[fact:f-aaaaaaaa]]\n[[fact:f-dddddddd]] <!-- tadu:allow f-1234abcd -->\n"
            f"[[fact:{B}]] <!-- tadu:allow {B} -->\nstale trip claimed trip retracted trip\n",
            "docs/other-trip.md": "other trip\n",
            "other/o.md": "other trip\n",
            "both/b.md": f"[[fact:{D}]]\n",
            "docs/bad.md": "x",
            "docs/note.txt": WAITING,
        },
        "docs",
    )
    (root / "docs/bad.md").write_bytes(b"\xff\xfe")
    outside = root.parent / "outside.md"
    outside.write_text("other trip\n")
    (root / "docs/link.md").symlink_to(outside)
    return root, collections(root.parent / f"{root.name}-facts")


def test_citations_and_tripwires(repo: tuple[Path, tuple[FactCollection, ...]]) -> None:
    root, cols = repo
    found = fact_document_findings(root, build_fact_index(cols), TODAY)
    rows = [(Path(f.path).relative_to(root).as_posix(), f.line, f.code) for f in found]
    assert rows == sorted(rows)
    assert rows == [
        ("both/b.md", 1, "D002"),
        ("docs/allowed.md", 2, "D005"),
        ("docs/bad.md", 0, "D006"),
        ("docs/cites.md", 1, "D003"),
        ("docs/cites.md", 3, "D002"),
        ("docs/cites.md", 4, "D004"),
        ("docs/cites.md", 5, "D001"),
        ("docs/cites.md", 6, "D001"),
        ("docs/cites.md", 6, "D001"),
        ("docs/cites.md", 8, "D005"),
        ("docs/trip.md", 1, "D005"),
        ("docs/trip.md", 2, "D005"),
        ("other/o.md", 1, "D005"),
    ]
    assert all(f.severity == "warning" for f in found if f.code in {"D002", "D004", "D006"})
    assert all(f.severity == "error" for f in found if f.code in {"D001", "D003", "D005"})
    messages = {(Path(f.path).name, f.line): f.message for f in found}
    assert B in messages[("cites.md", 1)]
    assert A in messages[("cites.md", 5)]
    assert B in messages[("cites.md", 5)]
    assert messages[("bad.md", 0)] == "not UTF-8 text, skipped"
    trip = [f.message for f in found if f.path.endswith("trip.md") and f.code == "D005"]
    assert all(B in m for m in trip)
    assert SPEC in trip[0]
    assert "notice is pending" in trip[1]
    assert "stale trip" in messages[("cites.md", 8)]


def test_a_link_out_of_the_checkout_is_no_document(
    repo: tuple[Path, tuple[FactCollection, ...]],
) -> None:
    assert checkout_document_path(repo[0], Path("docs/link.md")) is None


def docs_index(folder: Path) -> FactIndex:
    folder.mkdir()
    return build_fact_index((replace(tree(folder, [fact(A)]), scan=("docs/*.md",)),))


def test_ambiguous_and_unknown_citations_and_markers(
    repo: tuple[Path, tuple[FactCollection, ...]],
) -> None:
    root, cols = repo
    found = [
        f
        for f in fact_document_findings(root, build_fact_index(cols), TODAY)
        if f.path.endswith("cites.md") and f.code == "D001"
    ]
    assert "ambiguous" in found[0].message
    assert all("unknown" in f.message for f in found[1:])


def test_a_file_over_2_mb_is_d006_unread(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "r")
    commit(root, {"docs/ok.md": "x"}, "one")
    (root / "docs/big.md").write_bytes(b"x" * 3_000_000)
    index = docs_index(tmp_path / "f")
    found = fact_document_findings(root, index, TODAY)
    assert [(Path(f.path).name, f.code, f.severity) for f in found] == [
        ("big.md", "D006", "warning")
    ]
    assert "2 MB" in found[0].message


def test_without_scan_globs_nothing_is_read(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "r")
    (tmp_path / "f").mkdir()
    index = build_fact_index((tree(tmp_path / "f", [fact(A)]),))
    assert fact_document_findings(root, index, TODAY) == ()


@needs_permission_bits
def test_a_symlink_loop_and_an_unreadable_file_are_d006(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "r")
    commit(root, {"docs/ok.md": "x", "docs/closed.md": "x"}, "one")
    (root / "docs/loop.md").symlink_to("loop.md")
    (root / "docs/closed.md").chmod(0)
    index = docs_index(tmp_path / "f")
    try:
        found = fact_document_findings(root, index, TODAY)
    finally:
        (root / "docs/closed.md").chmod(0o600)
    assert [(Path(f.path).name, f.code, f.severity) for f in found] == [
        ("closed.md", "D006", "warning"),
        ("loop.md", "D006", "warning"),
    ]
    assert all("unreadable" in f.message for f in found)


def test_a_symlink_loop_between_two_documents_is_d006(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "r")
    commit(root, {"docs/ok.md": "x"}, "one")
    (root / "docs/a.md").symlink_to("b.md")
    (root / "docs/b.md").symlink_to("a.md")
    index = docs_index(tmp_path / "f")
    found = fact_document_findings(root, index, TODAY)
    assert [(Path(f.path).name, f.code) for f in found] == [("a.md", "D006"), ("b.md", "D006")]


def test_a_hang_prone_tripwire_is_skipped_and_a_long_line_is_cut(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "r")
    near = "a" * 40 + "!\n"
    commit(
        root,
        {
            "docs/near.md": near,
            "docs/far.md": "x" * 2000 + " needle\n",
            "docs/close.md": "x" * 1900 + " needle\n",
        },
        "docs",
    )
    (tmp_path / "f").mkdir()
    facts = [fact(A, tripwires=["(a+)+$", "a{99999999999}", "needle"])]
    index = build_fact_index((replace(tree(tmp_path / "f", facts), scan=("docs/*.md",)),))
    found = fact_document_findings(root, index, TODAY)
    assert [(Path(f.path).name, f.code) for f in found] == [("close.md", "D005")]


def test_a_report_under_an_evidence_root_is_read(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "r")
    archive = tmp_path / "archive"
    (archive / "dossier").mkdir(parents=True)
    (archive / "dossier" / "report.md").write_text(f"{WAITING}\n[[fact:{D}]]\n")
    (archive / "dossier" / "frozen.md").write_text(f"<!-- tadu:frozen -->\n{WAITING}\n")
    (tmp_path / "f").mkdir()
    collection = replace(
        tree(tmp_path / "f", [fact(B, tripwires=[SPEC]), fact(D, state="claimed")]),
        evidence_roots={"archive": archive},
        scan=("archive:dossier/*.md",),
    )
    found = fact_document_findings(root, build_fact_index((collection,)), TODAY)
    report = str(archive / "dossier" / "report.md")
    assert [(f.path, f.line, f.code) for f in found] == [(report, 1, "D005"), (report, 2, "D002")]
