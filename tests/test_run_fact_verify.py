import json
import shutil
from pathlib import Path

import pytest
from fact_add_argv import fact_add_argv
from fact_dir import fact_dir

from tadu.cli import main
from tadu.fact_seal import fact_seal
from tadu.is_fact_date import is_fact_date

QUOTE = "notified on 14 march"


def claim(directory: Path, *more: str, evidence: bool = True) -> Path:
    """A claimed fact (with a document source unless `evidence` is False); its open file."""
    before = set((directory / "open").glob("f-*.json")) if (directory / "open").exists() else set()
    source = ["--source-kind", "document", "--path", "p.txt", "--quote", QUOTE] if evidence else []
    (directory / "p.txt").write_text("It was notified on 14 March 2026")
    assert main([*fact_add_argv(directory, *source, *more), "--write"]) == 0
    return next(p for p in (directory / "open").glob("f-*.json") if p not in before)


def verify(directory: Path, path: Path, *more: str) -> int:
    return main(["fact", "verify", path.stem, "--by", "owner", "--dir", str(directory), *more])


def test_verify_seals_and_moves_the_fact(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert verify(directory, path, "--write") == 0
    written = directory / "closed" / path.name
    fact = json.loads(written.read_text())
    assert not path.exists()
    assert (fact["state"], fact["verified_by"]) == ("verified", "owner")
    assert is_fact_date(fact["verified"])
    assert fact["sources"][0]["checks"] == {"hash": "ok", "quote": "found"}
    assert fact["seal"] == fact_seal({k: v for k, v in fact.items() if k != "seal"})


def test_a_dry_run_writes_nothing(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    before = path.read_bytes()
    assert verify(directory, path) == 0
    assert "would write" in capsys.readouterr().out
    assert path.read_bytes() == before
    assert not (directory / "closed").exists()


@pytest.mark.parametrize("by", ["agent:claude", "Agent:x", " "])
def test_an_agent_or_blank_verifier_is_refused(
    fact_repo: Path, capsys: pytest.CaptureFixture[str], by: str
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    before = path.read_bytes()
    argv = ["fact", "verify", path.stem, "--by", by, "--dir", str(directory), "--write"]
    assert main(argv) == 1
    assert "never agent:<name>" in capsys.readouterr().err
    assert path.read_bytes() == before
    assert not (directory / "closed").exists()


def test_a_changed_evidence_file_is_refused(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    (directory / "p.txt").write_text("It was notified on 14 March 2027")
    before = path.read_bytes()
    assert verify(directory, path, "--write") == 1
    assert "V008" in capsys.readouterr().err
    assert path.read_bytes() == before


def test_a_fact_without_sources_is_refused(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory, evidence=False)
    assert verify(directory, path, "--write") == 1
    assert "needs at least one source" in capsys.readouterr().err
    assert path.exists()


def test_only_a_claimed_fact_can_be_verified(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert verify(directory, path, "--write") == 0
    assert verify(directory, path, "--write") == 1
    assert "only a claimed fact can be verified" in capsys.readouterr().err


def test_a_successor_verifies_once(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    old = claim(directory)
    assert verify(directory, old, "--write") == 0
    first = claim(directory, "--supersedes", old.stem)
    second = claim(directory, "--supersedes", old.stem)
    assert verify(directory, first, "--write") == 0
    capsys.readouterr()
    assert verify(directory, second, "--write") == 1
    assert "is not current" in capsys.readouterr().err
    assert second.exists()


def test_a_claimed_target_cannot_be_superseded(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    old = claim(directory)
    new = claim(directory, "--supersedes", old.stem)
    assert verify(directory, new, "--write") == 1
    assert "is not current" in capsys.readouterr().err


@pytest.mark.parametrize("left", ["claimed", "verified"])
def test_a_rerun_after_an_interrupted_move_finishes(fact_repo: Path, left: str) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    claimed_text = path.read_text()
    assert verify(directory, path, "--write") == 0
    done = directory / "closed" / path.name
    closed_text = done.read_text()
    path.write_text(claimed_text if left == "claimed" else closed_text)
    assert verify(directory, path, "--write") == 0
    assert not path.exists()
    assert done.read_text() == closed_text


def test_empty_values_do_not_break_the_seal(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    data = json.loads(path.read_text())
    path.write_text(json.dumps({**data, "notes": [], "x-tag": ""}))
    assert verify(directory, path, "--write") == 0
    fact = json.loads((directory / "closed" / path.name).read_text())
    assert fact["seal"] == fact_seal(fact)


def test_an_edited_open_copy_is_not_discarded(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    claimed = json.loads(path.read_text())
    assert verify(directory, path, "--write") == 0
    done = directory / "closed" / path.name
    path.write_text(json.dumps({**claimed, "statement": ["Edited."]}))
    kept = (path.read_bytes(), done.read_bytes())
    assert verify(directory, path, "--write") == 1
    assert "was edited" in capsys.readouterr().err
    assert (path.read_bytes(), done.read_bytes()) == kept


def test_a_rerun_with_a_different_file_in_the_way_is_refused(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    (directory / "closed").mkdir()
    shutil.copy(path, directory / "closed" / path.name)
    assert verify(directory, path, "--write") == 1
    assert path.exists()
