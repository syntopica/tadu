import shutil
from pathlib import Path

from build_changes_repo import build_changes_repo
from ready_template import ready_template


def changes_repo(root: Path) -> Path:
    """A copy of the repository `build_changes_repo` describes, at root."""
    shutil.copytree(ready_template(build_changes_repo), root, dirs_exist_ok=True)
    return root
