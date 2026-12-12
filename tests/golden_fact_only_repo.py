from pathlib import Path

from git_repo import commit, git_repo
from golden_fact_collection import golden_fact_collection


def fact_only_repo(tmp: Path) -> Path:
    """A git repository with one committed fact collection and no task backlog."""
    git_repo(tmp)
    golden_fact_collection(tmp / "facts")
    commit(tmp, {}, "facts")
    return tmp
