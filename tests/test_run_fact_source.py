import json
from pathlib import Path

import pytest
from fact_dir import claimed_fact_file, fact_dir

from tadu.cli import main


def test_a_document_source_is_added_with_its_hash(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    (directory / "p.txt").write_text("notified on 14 March 2026")
    argv = ["fact", "source", path.stem[:10], "document", "--dir", str(directory)]
    assert main([*argv, "--path", "p.txt", "--quote", "notified on 14 March", "--write"]) == 0
    [source] = json.loads(path.read_text())["sources"]
    assert source["kind"] == "document"
    assert len(source["sha256"]) == 64


def test_a_second_source_is_appended(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    argv = ["fact", "source", path.stem, "attestation", "--dir", str(directory), "--write"]
    for who in ("a", "b"):
        assert main([*argv, "--attested-by", who, "--date", "2026-01-01", "--quote", "q"]) == 0
    assert [s["by"] for s in json.loads(path.read_text())["sources"]] == ["a", "b"]


def test_a_dry_run_changes_nothing(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    before = path.read_text()
    argv = ["fact", "source", path.stem, "url", "--dir", str(directory), "--url", "u"]
    assert main([*argv, "--retrieved", "2026-01-01", "--quote", "q"]) == 0
    assert path.read_text() == before


def test_a_closed_fact_takes_no_source(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    closed = directory / "closed"
    closed.mkdir()
    fact = json.loads(path.read_text()) | {
        "state": "dropped",
        "closed": "2026-12-12",
        "resolution": "R",
    }
    path.unlink()
    (closed / path.name).write_text(json.dumps(fact))
    argv = ["fact", "source", path.stem, "url", "--dir", str(directory), "--write"]
    assert main([*argv, "--url", "u", "--retrieved", "2026-01-01", "--quote", "q"]) == 1
    assert "sources of a claimed fact only" in capsys.readouterr().err


def test_an_unknown_fact_is_exit_two(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    argv = ["fact", "source", "f-ffffffff", "url", "--dir", str(fact_dir(fact_repo))]
    assert main(argv) == 2
    assert "no fact f-ffffffff" in capsys.readouterr().err


def test_a_mistyped_quote_is_replaced(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claimed_fact_file(directory)
    (directory / "p.txt").write_text("notified on 14 March 2026")
    argv = ["fact", "source", path.stem, "document", "--dir", str(directory), "--write"]
    for quote in ("notified on 41 March", "2026"):
        assert main([*argv, "--path", "p.txt", "--quote", quote]) == 0
    right = ("--path", "p.txt", "--quote", "14 March")
    assert main([*argv, *right, "--replace", "0"]) == 0
    assert [s["quote"] for s in json.loads(path.read_text())["sources"]] == ["14 March", "2026"]
    before = path.read_text()
    assert main([*argv, *right, "--replace", "2"]) == 2
    assert "--replace 2: the fact has 2 sources" in capsys.readouterr().err
    assert path.read_text() == before
