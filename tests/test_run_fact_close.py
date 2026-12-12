import json
from pathlib import Path

import pytest
from fact_dir import fact_dir
from test_run_fact_verify import claim

from tadu.cli import main


def close(directory: Path, name: str, path: Path, *more: str) -> int:
    argv = ["fact", name, path.stem, "--dir", str(directory), *more]
    return main(argv)


def test_refute_closes_a_fact_with_sources(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert close(directory, "refute", path, "--resolution", "Letter was a draft", "--write") == 0
    fact = json.loads((directory / "closed" / path.name).read_text())
    assert (fact["state"], fact["resolution"]) == ("refuted", "Letter was a draft")
    assert "seal" not in fact
    assert "verified_by" not in fact
    assert not path.exists()


def test_refute_without_sources_is_refused(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory, evidence=False)
    assert close(directory, "refute", path, "--resolution", "no", "--write") == 1
    assert "sources" in capsys.readouterr().err
    assert path.exists()


def test_drop_needs_no_sources(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory, evidence=False)
    assert close(directory, "drop", path, "--resolution", "Not needed", "--write") == 0
    fact = json.loads((directory / "closed" / path.name).read_text())
    assert (fact["state"], fact["resolution"]) == ("dropped", "Not needed")


def test_a_dry_run_writes_nothing(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert close(directory, "drop", path, "--resolution", "x") == 0
    assert "would write" in capsys.readouterr().out
    assert path.exists()
    assert not (directory / "closed").exists()


def test_a_blank_resolution_is_refused(fact_repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert close(directory, "drop", path, "--resolution", " ", "--write") == 1
    assert "resolution" in capsys.readouterr().err
    assert path.exists()


def test_only_a_claimed_fact_can_be_closed(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert close(directory, "drop", path, "--resolution", "r", "--write") == 0
    assert close(directory, "refute", path, "--resolution", "r", "--write") == 1
    assert "only a claimed fact can be closed" in capsys.readouterr().err


def test_a_rerun_after_an_interrupted_move_finishes(fact_repo: Path) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    claimed_text = path.read_text()
    assert close(directory, "refute", path, "--resolution", "r", "--write") == 0
    done = directory / "closed" / path.name
    closed_text = done.read_text()
    path.write_text(claimed_text)
    assert close(directory, "refute", path, "--resolution", "r", "--write") == 0
    assert not path.exists()
    assert done.read_text() == closed_text


def test_an_edited_open_copy_is_not_discarded(
    fact_repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    directory = fact_dir(fact_repo)
    path = claim(directory)
    assert close(directory, "refute", path, "--resolution", "r", "--write") == 0
    done = directory / "closed" / path.name
    edited = {**json.loads(done.read_text()), "state": "claimed", "statement": ["Edited."]}
    path.write_text(json.dumps(edited))
    kept = (path.read_bytes(), done.read_bytes())
    assert close(directory, "refute", path, "--resolution", "r", "--write") == 1
    assert "was edited" in capsys.readouterr().err
    assert (path.read_bytes(), done.read_bytes()) == kept
