from pathlib import Path

import pytest
from sample_fact_repo import CLAIMED, sample_fact_repo
from sample_fact_tree import A, B, D
from with_slashes import with_slashes

from tadu.cli import main


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return sample_fact_repo(tmp_path_factory.mktemp("show"))


def show(repo: Path, text: str, capsys: pytest.CaptureFixture[str]) -> list[str]:
    capsys.readouterr()
    assert main(["fact", "show", text, "--dir", str(repo)]) == 0
    return with_slashes(capsys.readouterr().out).splitlines()


def test_a_superseded_fact_names_its_successor_and_its_citing_documents(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lines = show(repo, "f-aaaaaaaa-0000-4000-8000-000000000001", capsys)
    assert " superseded housing/a/" in lines[0]
    assert "title: The housing authority's letter was received" in lines
    assert "statement: The authority's letter was notified on 2026-03-14." in lines
    assert f"successor: {B}" in lines
    assert "cited by: reports/r.md:2" in lines
    assert not any(line.startswith("predecessor") for line in lines)


def test_the_successor_names_its_predecessor(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    lines = show(repo, B, capsys)
    assert f"predecessor: {A}" in lines
    assert "cited by: reports/r.md:3" in lines


def test_a_citation_by_prefix_and_an_uncited_fact(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert "cited by: reports/r.md:4" in show(repo, D[:10], capsys)
    lines = show(repo, CLAIMED, capsys)
    assert not any(line.startswith("cited by") for line in lines)


def test_a_hit_in_a_frozen_file_is_marked(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (repo / "reports" / "old.md").write_text(f"<!-- tadu:frozen -->\n[[fact:{B}]]\n")
    (repo / "reports" / "bin.md").write_bytes(b"\xff")
    assert "cited by: reports/old.md:2 (frozen)" in show(repo, B, capsys)


def test_unknown_and_ambiguous_ids_are_scope_errors(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    assert main(["fact", "show", "f-eeeeeeee", "--dir", str(repo)]) == 2
    assert "no fact f-eeeeeeee" in capsys.readouterr().err
    assert main(["fact", "show", "f-aaaaaaaa", "--dir", str(repo)]) == 2
    assert A in capsys.readouterr().err
