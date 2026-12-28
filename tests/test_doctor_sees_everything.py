"""doctor never passes over what it could not check."""

import json
import os
import shutil
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from needs_permission_bits import needs_permission_bits
from sample_fact_repo import MANIFEST
from sample_task import sample_id, sample_task
from task_backlog import task_backlog
from with_slashes import with_slashes

from tadu.cli import main

NEWER = {"tadu": 3, "categories": {"core": "Core"}}


def doctor(capsys: pytest.CaptureFixture[str], *roots: Path) -> tuple[int, str]:
    status = main(["doctor", *map(str, roots)])
    return status, capsys.readouterr().out


def fact_repo(root: Path) -> Path:
    git_repo(root)
    commit(root, {"facts/tadu-facts.json": json.dumps(MANIFEST), "facts/facts/x.json": "{"}, "A")
    return root


def test_a_checkout_git_refuses_is_an_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(fact_repo(tmp_path), [sample_task(1)])
    monkeypatch.setenv("GIT_TEST_ASSUME_DIFFERENT_OWNER", "1")
    status, out = doctor(capsys, root)
    assert status == 1
    assert "error E002 git cannot read this checkout" in out
    assert "dubious ownership" in out


def test_a_repository_with_two_backlogs_has_its_own_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    both, other = tmp_path / "both", tmp_path / "other"
    task_backlog(both, [sample_task(1)])
    (both / "todo/open").mkdir(parents=True)
    (both / "todo/tadu.json").write_text(json.dumps(NEWER | {"tadu": 2}))
    (both / "todo/open" / f"{sample_id(2)}.json").write_text(json.dumps(sample_task(2)))
    task_backlog(other, [])
    status, out = doctor(capsys, both, other)
    assert status == 1
    assert "error C009" in out
    assert "C007" not in out


def test_a_damaged_index_is_an_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = task_backlog(fact_repo(tmp_path), [])
    (root / ".git/index").write_bytes(b"not an index")
    status, out = doctor(capsys, root)
    assert (status, "error E002" in out) == (1, True)


def test_without_git_only_the_tasks_are_checked(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(fact_repo(tmp_path), [])
    monkeypatch.setattr(shutil, "which", lambda _: None)
    assert "E002" not in doctor(capsys, root)[1]


def test_an_empty_git_folder_is_no_checkout(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (tmp_path / ".git").mkdir()
    assert "E002" not in doctor(capsys, task_backlog(tmp_path, []))[1]


def test_task_files_no_command_reads_are_named(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    file = root / f".tadu/open/{sample_id(1)}.json"
    (root / ".tadu/opne/deep").mkdir(parents=True)
    shutil.copy(file, root / ".tadu/opne/deep")
    file.rename(root / ".tadu" / file.name)
    status, printed = doctor(capsys, root)
    out = with_slashes(printed)
    assert status == 1
    assert (
        f".tadu/{file.name}:0: error J006 a task file in .tadu/, where no command reads it" in out
    )
    assert "error J006 a task file in .tadu/opne/deep/" in out


def test_a_newer_repository_does_not_hide_the_others(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    newer = task_backlog(tmp_path / "newer", [], NEWER)
    broken = task_backlog(tmp_path / "broken", [])
    (broken / ".tadu/open").mkdir()
    (broken / f".tadu/open/{sample_id(1)}.json").write_text("{")
    status, out = doctor(capsys, newer, broken)
    assert status == 1
    assert out.count("error C007") == 1
    assert "error J001" in out


@needs_permission_bits
@pytest.mark.parametrize("folder", ["open", "closed", "archive"])
def test_a_task_folder_that_cannot_be_listed_is_an_error(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], folder: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    locked = root / ".tadu" / folder
    locked.mkdir(exist_ok=True)
    locked.chmod(0)
    try:
        if os.access(locked, os.R_OK):
            pytest.skip("this user reads every folder")
        status, out = doctor(capsys, root)
        listed = main(["list", str(root), "--done-days", "30"])
        said = capsys.readouterr().err
        added = main(["add", str(root), "--title", "New", "--write"])
    finally:
        locked.chmod(0o755)
    assert (status, "error E001" in out) == (1, True)
    assert (listed, "Permission denied" in said) == (0, True)
    assert added == 2


def test_a_lost_configuration_is_reported_beside_facts(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(fact_repo(tmp_path), [sample_task(1)])
    (root / ".tadu/tadu.json").unlink()
    assert "error C001" in doctor(capsys, root)[1]


def test_a_finding_stays_on_its_line(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    config = {"tadu": 2, "categories": {"core": "Core"}, "a\nTODO.md:1: error T003 forged": 1}
    out = doctor(capsys, task_backlog(tmp_path, [], config))[1]
    assert "unknown key a\\u000aTODO.md:1: error T003 forged" in out
    assert not any(line.startswith("TODO.md:1") for line in out.splitlines())


def test_a_closed_item_in_a_code_fence_is_an_example(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    text = "# TODO\n\n```\n- [x] an example\n```\n\n- [x] left here\n"
    (tmp_path / "TODO.md").write_text(text)
    out = doctor(capsys, tmp_path)[1]
    assert "TODO.md:7: error T003" in out
    assert out.count("T003") == 1
