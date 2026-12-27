from pathlib import Path

from git_repo import commit, git, git_repo

from tadu.git_log_commits import git_log_commits


def test_commits_that_changed_the_paths(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "shop")
    first = commit(root, {"TODO.md": "- [ ] A.\n"}, "Add A")
    commit(root, {"README.md": "hi\n"}, "Readme")
    last = commit(root, {"TODO.md": "- [ ] B.\n"}, "B instead", author="Bob")
    found = git_log_commits(root, (":(literal)TODO.md",))
    assert [(c.sha, c.author, c.date[:10]) for c in found] == [
        (last, "Bob", "2026-11-03"),
        (first, "Ana", "2026-11-01"),
    ]
    assert found[1].files[0].path == "TODO.md"
    assert found[1].files[0].before == ("0" * 40,)


def test_repository_without_commits(tmp_path: Path) -> None:
    assert git_log_commits(git_repo(tmp_path / "shop"), (":(literal)TODO.md",)) == ()


def test_subjects_git_would_write_otherwise(tmp_path: Path) -> None:
    root = git_repo(tmp_path / "shop")
    commit(root, {"TODO.md": "- [ ] A.\n"}, "Café \x1e \x1f")
    commit(root, {"TODO.md": "- [ ] B.\n"}, ":100644 colon")
    git(root, "config", "i18n.logOutputEncoding", "ISO-8859-1")
    found = git_log_commits(root, (":(literal)TODO.md",))
    assert [c.subject for c in found] == [":100644 colon", "Café \x1e \x1f"]
    assert [len(c.files) for c in found] == [1, 1]
