from pathlib import Path

from git_repo import git_repo
from golden_fact_collection import golden_fact_collection


def fact_only_repo(tmp: Path) -> Path:
    """A git repository with one fact collection and no task backlog."""
    git_repo(tmp)
    golden_fact_collection(tmp / "facts")
    return tmp
