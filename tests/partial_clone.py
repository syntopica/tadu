from pathlib import Path

from git_repo import git


def partial_clone(remote: Path, place: Path, left_out: str = "blob:none") -> Path:
    """A clone of the bare `remote` without its files, or without what else is `left_out`."""
    git(remote, "config", "uploadpack.allowFilter", "true")
    asked = ("--no-checkout", f"--filter={left_out}", "--branch", "main")
    git(remote, "clone", "-q", *asked, remote.as_uri(), str(place))
    git(place, "config", "user.name", "Ana")
    git(place, "config", "user.email", "ana@example.com")
    return place
