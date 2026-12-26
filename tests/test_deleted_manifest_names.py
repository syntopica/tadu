import json
from pathlib import Path

import pytest
from git_repo import commit, git, git_repo

import tadu.deleted_manifest_names
from tadu.deleted_manifest_names import deleted_manifest_names
from tadu.run_git import run_git

NAME = "tadu-facts.json"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    root = git_repo(tmp_path / "shop")
    commit(root, {f"one/{NAME}": "{}", f"two/{NAME}": "{}"}, "Add")
    commit(root, {f"one/{NAME}": ""}, "Drop one")
    return root


@pytest.fixture
def walks(monkeypatch: pytest.MonkeyPatch) -> list[tuple[str, ...]]:
    """The revisions each `git log` was asked for."""
    asked: list[tuple[str, ...]] = []

    def counted(top: Path, args: tuple[str, ...]) -> str:
        if args[0] == "log":
            asked.append(args[args.index("--format=") + 1 : args.index("--")])
        return run_git(top, args)

    monkeypatch.setattr(tadu.deleted_manifest_names, "run_git", counted)
    return asked


def test_an_unchanged_head_walks_no_history(repo: Path, walks: list[tuple[str, ...]]) -> None:
    head = git(repo, "rev-parse", "HEAD").strip()
    assert [deleted_manifest_names(repo) for _ in range(3)] == [(f"one/{NAME}",)] * 3
    assert walks == [(head,)]


def test_new_commits_are_walked_alone(repo: Path, walks: list[tuple[str, ...]]) -> None:
    old = git(repo, "rev-parse", "HEAD").strip()
    deleted_manifest_names(repo)
    new = commit(repo, {f"two/{NAME}": ""}, "Drop two")
    assert deleted_manifest_names(repo) == (f"one/{NAME}", f"two/{NAME}")
    assert walks == [(old,), (new, f"^{old}")]


def test_a_deletion_on_a_merged_branch_is_found(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "side")
    commit(repo, {f"two/{NAME}": ""}, "Drop two")
    git(repo, "checkout", "-q", "main")
    commit(repo, {"a.md": "a"}, "Other")
    assert deleted_manifest_names(repo) == (f"one/{NAME}",)
    git(repo, "merge", "-q", "--no-edit", "side", day=9)
    assert deleted_manifest_names(repo) == (f"one/{NAME}", f"two/{NAME}")


def test_a_rewritten_history_is_walked_again(repo: Path, walks: list[tuple[str, ...]]) -> None:
    deleted_manifest_names(repo)
    git(repo, "reset", "-q", "--hard", "HEAD~1")
    assert deleted_manifest_names(repo) == ()
    assert [len(revisions) for revisions in walks] == [1, 1]


def test_without_a_cache_or_with_a_broken_one(
    repo: Path, private_item_cache: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    expected = deleted_manifest_names(repo)
    (cache,) = private_item_cache.glob("deletions-*")
    data = json.loads(cache.read_text())
    for head in ("gone", ["--all"], ["1" * 40]):
        cache.write_text(json.dumps({**data, "entries": {"head": head, "names": ["x"]}}))
        assert deleted_manifest_names(repo) == expected
    monkeypatch.setenv("TADU_NO_CACHE", "1")
    assert deleted_manifest_names(repo) == expected


def test_a_deletion_made_by_the_merge_itself_is_found(repo: Path) -> None:
    git(repo, "checkout", "-q", "-b", "side")
    commit(repo, {"b.md": "b"}, "Side")
    git(repo, "checkout", "-q", "main")
    commit(repo, {"a.md": "a"}, "Other")
    git(repo, "merge", "-q", "--no-commit", "side")
    git(repo, "rm", "-q", f"two/{NAME}")
    git(repo, "commit", "-q", "-m", "Merge", day=9)
    assert deleted_manifest_names(repo) == (f"one/{NAME}", f"two/{NAME}")


def test_a_folder_that_starts_with_a_space_keeps_its_name(repo: Path) -> None:
    commit(repo, {f" old/{NAME}": "{}"}, "Add")
    commit(repo, {f" old/{NAME}": ""}, "Drop")
    assert deleted_manifest_names(repo) == (f" old/{NAME}", f"one/{NAME}")
