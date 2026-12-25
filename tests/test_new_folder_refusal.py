import subprocess
from pathlib import Path

import pytest
from git_repo import commit, git, git_repo
from legacy_backlog import legacy_backlog
from sample_task import sample_id, sample_task

from tadu.new_folder_refusal import new_folder_refusal

BEFORE = "todo/open/t-new.json"


def test_outside_git_and_a_taken_place(tmp_path: Path) -> None:
    root = legacy_backlog(tmp_path, [])
    assert new_folder_refusal(root, BEFORE) is None
    (root / ".tadu").write_text("mine\n")
    assert new_folder_refusal(root, BEFORE) == ".tadu/ already exists; move it away first"


@pytest.mark.parametrize(
    ("ignored", "said"),
    [
        ("/*\n!/todo/\n", "git ignores .tadu but not todo/open/t-new.json"),
        ("todo/\n", "git ignores todo/open/t-new.json but not .tadu"),
        ("todo/\n.tadu/\n", None),
    ],
)
def test_git_ignores_only_one_place(tmp_path: Path, ignored: str, said: str | None) -> None:
    root = git_repo(tmp_path)
    (root / ".gitignore").write_text(ignored)
    refusal = new_folder_refusal(root, BEFORE)
    assert refusal is None if said is None else said in (refusal or "")


def test_an_unfinished_merge(tmp_path: Path) -> None:
    root = legacy_backlog(git_repo(tmp_path), [sample_task(1)])
    name = f"todo/open/{sample_id(1)}.json"
    commit(root, {}, "Base")
    git(root, "checkout", "-q", "-b", "side")
    commit(root, {name: "side\n"}, "Side")
    git(root, "checkout", "-q", "main")
    commit(root, {name: "main\n"}, "Main")
    with pytest.raises(subprocess.CalledProcessError):
        git(root, "merge", "-q", "side")
    assert new_folder_refusal(root, BEFORE) == "git has unmerged tasks; finish the merge first"
