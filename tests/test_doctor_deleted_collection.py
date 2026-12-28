import json
from pathlib import Path

import pytest
from fact_history_repo import fact_file
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A, B
from sealed_fact import sealed_fact
from with_slashes import with_slashes

from tadu.canonical_fact_text import canonical_fact_text
from tadu.cli import main


def test_doctor_reports_each_fact_of_a_collection_deleted_in_history(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = git_repo(tmp_path)
    files = {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A), **fact_file(B)}
    commit(root, files, "verify")
    gone = commit(root, dict.fromkeys(files, ""), "delete the collection")
    assert main(["doctor", str(root)]) == 1
    lines = [line for line in capsys.readouterr().out.splitlines() if "V007" in line]
    assert len(lines) == 2
    assert all(gone in line and "error" in line for line in lines)
    assert {line.split()[5] for line in lines} == {A, B}


def moved_collection(root: Path, *, edit: bool) -> str:
    """Verify A in facts/, then move the collection to facts2/ in one commit, editing A if asked."""
    git_repo(root)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), **fact_file(A)}, "verify")
    moved = {"facts/tadu-facts.json": "", f"facts/closed/{A}.json": ""}
    moved["facts2/tadu-facts.json"] = json.dumps(MANIFEST)
    change = {"title": "Edited"} if edit else {}
    text = canonical_fact_text(sealed_fact(A, subject=A[-3:], **change))
    moved[f"facts2/closed/{A}.json"] = text
    return commit(root, moved, "move the collection")


def test_a_moved_collection_without_an_edit_is_clean(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    moved_collection(tmp_path, edit=False)
    assert main(["doctor", str(tmp_path)]) == 0
    assert "V007" not in capsys.readouterr().out


def test_moving_a_collection_while_editing_a_verified_fact_is_v007(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    moved_collection(tmp_path, edit=True)
    assert main(["doctor", str(tmp_path)]) == 1
    lines = [line for line in capsys.readouterr().out.splitlines() if "V007" in line]
    assert len(lines) == 1
    assert f"facts2/closed/{A}.json" in with_slashes(lines[0])
    assert "working tree" in lines[0]
