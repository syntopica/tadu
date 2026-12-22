from pathlib import Path

from git_repo import commit, git, git_repo


def build_remote_repo(directory: Path) -> None:
    """`remote.git` and `clone` in `directory`, as `remote_repo` describes them."""
    bare = directory / "remote.git"
    bare.mkdir(parents=True)
    git(bare, "init", "-q", "--bare", "-b", "main")
    clone = git_repo(directory / "clone")
    git(clone, "config", "user.name", "Ana")
    git(clone, "config", "user.email", "ana@example.com")
    git(clone, "remote", "add", "origin", str(bare))
    commit(clone, {"README.md": "shop\n"}, "Start")
    git(clone, "push", "-q", "origin", "main")
