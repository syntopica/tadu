from pathlib import Path

from git_repo import git, git_repo


def test_a_test_repository_skips_what_only_a_kept_one_needs(tmp_path: Path) -> None:
    repo = git_repo(tmp_path / "repo")
    assert git(repo, "config", "core.fsync").strip() == "none"
    assert git(repo, "config", "maintenance.auto").strip() == "false"
    assert not (repo / ".git" / "hooks").exists()
