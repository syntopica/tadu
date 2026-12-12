from pathlib import Path

from git_repo import git_repo
from golden_fact_collection import golden_fact_collection
from golden_format2_repo import format2_repo


def mixed_repo(tmp: Path) -> Path:
    """The format 2 golden repository, in git, with a clean fact collection beside its tasks."""
    format2_repo(tmp)
    git_repo(tmp)
    golden_fact_collection(tmp / "facts")
    return tmp
