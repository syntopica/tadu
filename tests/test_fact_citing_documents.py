from dataclasses import replace
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from sample_fact_tree import A, B, fact, tree

from tadu.build_fact_index import build_fact_index
from tadu.fact_citing_documents import fact_citing_documents


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    root = git_repo(tmp_path_factory.mktemp("cite"))
    commit(
        root,
        {
            "reports/one.md": f"x\n[[fact:{A}]] and [[fact:{B}]]\n",
            "reports/old/two.md": f"[[fact:{A}]]\n",
            "reports/three.md": f"[[fact:{A}]] <!-- tadu:allow {A} -->\n[[fact:f-9]]\n",
            "reports/big.md": f"[[fact:{A}]]\n" + "x" * (2 * 1024 * 1024),
            "reports/bad.md": "x",
            "elsewhere/four.md": f"[[fact:{A}]]\n",
            "reports/gone.md": f"[[fact:{A}]]\n",
        },
        "first",
    )
    (root / "reports/gone.md").unlink()
    (root / "reports/bad.md").write_bytes(b"[[fact:" + A.encode() + b"]]\n\xff")
    return root


def test_scan_globs_exclusions_and_skips(repo: Path, tmp_path: Path) -> None:
    base = tree(tmp_path, [fact(A), fact(B)])
    one = replace(base, scan=("reports/**/*.md",), scan_exclude=("reports/old/**",))
    two = replace(base, scan=("reports/**/*.md",), scan_exclude=())
    found = fact_citing_documents(build_fact_index((one,)), repo, A)
    assert found == ((Path("reports/one.md"), 2), (Path("reports/three.md"), 1))
    both = fact_citing_documents(build_fact_index((one, two)), repo, A)
    assert (Path("reports/old/two.md"), 1) in both
    assert fact_citing_documents(build_fact_index((one,)), repo, B) == (
        (Path("reports/one.md"), 2),
    )


def test_a_collection_without_scan_scans_nothing(repo: Path, tmp_path: Path) -> None:
    assert fact_citing_documents(build_fact_index((tree(tmp_path, [fact(A)]),)), repo, A) == ()


def test_a_symlink_that_leaves_the_checkout_is_skipped(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "repo")
    outside = tmp_path / "outside.md"
    outside.write_text(f"[[fact:{A}]]\n")
    (root / "reports").mkdir()
    (root / "reports" / "link.md").symlink_to(outside)
    (root / "reports" / "inside.md").write_text(f"[[fact:{A}]]\n")
    (root / "reports" / "alias.md").symlink_to("inside.md")
    commit(root, {}, "links")
    (tmp_path / "t").mkdir()
    index = build_fact_index((replace(tree(tmp_path / "t", [fact(A)]), scan=("reports/*.md",)),))
    found = fact_citing_documents(index, root, A)
    assert [p.name for p, _ in found] == ["alias.md", "inside.md"]


def test_a_symlink_loop_is_skipped(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "repo")
    (root / "reports").mkdir()
    (root / "reports" / "a.md").symlink_to("b.md")
    (root / "reports" / "b.md").symlink_to("a.md")
    commit(root, {}, "loop")
    (tmp_path / "t").mkdir()
    index = build_fact_index((replace(tree(tmp_path / "t", [fact(A)]), scan=("reports/*.md",)),))
    assert fact_citing_documents(index, root, A) == ()


def test_a_file_under_an_evidence_root_is_shown_by_its_full_path(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "repo")
    archive = tmp_path / "archive"
    (archive / "dossier").mkdir(parents=True)
    (archive / "dossier" / "r.md").write_text(f"x\n[[fact:{A}]]\n")
    (archive / "dossier" / "leak.md").symlink_to(tmp_path / "repo")
    (tmp_path / "t").mkdir()
    collection = replace(
        tree(tmp_path / "t", [fact(A)]),
        evidence_roots={"archive": archive},
        scan=("archive:dossier/*.md",),
    )
    found = fact_citing_documents(build_fact_index((collection,)), root, A)
    assert found == ((archive / "dossier" / "r.md", 2),)
