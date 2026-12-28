import json
from pathlib import Path

import pytest
from sample_fact_repo import CLAIMED, MANIFEST, sample_fact_repo
from sample_fact_tree import B, C, D
from with_slashes import with_slashes

from tadu.cli import main


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return sample_fact_repo(tmp_path_factory.mktemp("list"))


def listed(repo: Path, *options: str, capsys: pytest.CaptureFixture[str]) -> list[str]:
    capsys.readouterr()
    assert main(["fact", "list", "--dir", str(repo), *options]) == 0
    return [line.split()[0] for line in capsys.readouterr().out.splitlines()]


def test_default_shows_current_retracted_and_claimed(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    assert main(["fact", "list", "--dir", str(repo / "facts")]) == 0
    captured = capsys.readouterr()
    lines = captured.out.splitlines()
    assert [line.split()[0] for line in lines] == [B, D, CLAIMED, C]
    assert " current housing/a/" in lines[0]
    assert " retracted tax/c/" in lines[3]
    assert " stale housing/d/" in lines[1]
    assert lines[2].endswith("[attested]")
    assert "skipped" in captured.err
    assert "other/tadu-facts.json" in with_slashes(captured.err)
    assert captured.err.count("\n") == 1


def test_status_options_topic_and_subject(repo: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert listed(repo, "--current", capsys=capsys) == [B, D, C]
    assert listed(repo, "--stale", capsys=capsys) == [D]
    assert listed(repo, "--claimed", capsys=capsys) == [CLAIMED]
    assert listed(repo, "--stale", "--claimed", capsys=capsys) == [D, CLAIMED]
    assert listed(repo, "--topic", "tax", capsys=capsys) == [C]
    assert listed(repo, "--subject", "d", "--stale", capsys=capsys) == [D]
    assert listed(repo, "--topic", "none", capsys=capsys) == []


def test_json_is_the_stored_objects_with_status_sorted_by_id(
    repo: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    capsys.readouterr()
    assert main(["fact", "list", "--dir", str(repo), "--json"]) == 0
    objects = json.loads(capsys.readouterr().out)
    assert [o["id"] for o in objects] == [B, C, D, CLAIMED]
    assert [o["status"] for o in objects] == ["current", "retracted", "stale", "claimed"]
    assert objects[0]["title"] == "The housing authority's letter was received"


def test_outside_git_is_a_scope_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    capsys.readouterr()
    assert main(["fact", "list", "--dir", str(tmp_path)]) == 2
    assert "git checkout" in capsys.readouterr().err


def test_a_collection_directory_lists_only_that_collection(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = sample_fact_repo(tmp_path)
    (root / "more").mkdir()
    (root / "more" / "tadu-facts.json").write_text(json.dumps(MANIFEST))
    assert listed(root / "facts", capsys=capsys) == [B, D, CLAIMED, C]
    assert listed(root / "more", capsys=capsys) == []
    assert listed(root, capsys=capsys) == [B, D, CLAIMED, C]
