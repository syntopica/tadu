from pathlib import Path

from git_repo import commit, git, git_repo


def remote_repo(directory: Path) -> tuple[Path, Path]:
    """A bare remote and a clone of it with one pushed commit and its own identity."""
    bare = directory / "remote.git"
    bare.mkdir(parents=True)
    git(bare, "init", "-q", "--bare", "-b", "main")
    clone = git_repo(directory / "clone")
    git(clone, "config", "user.name", "Ana")
    git(clone, "config", "user.email", "ana@example.com")
    git(clone, "remote", "add", "origin", str(bare))
    commit(clone, {"README.md": "shop\n"}, "Start")
    git(clone, "push", "-q", "origin", "main")
    return bare, clone
