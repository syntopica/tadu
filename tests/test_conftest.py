import os
import subprocess
import sys
from pathlib import Path

# what a test run does: import conftest first, then commit in a repository of its own
SCRIPT = """
import conftest, sys
from pathlib import Path
from git_repo import commit, git_repo
commit(git_repo(Path(sys.argv[1])), {"a.txt": "a"}, "Add")
"""


def test_an_outer_gits_index_is_not_written(tmp_path: Path) -> None:
    outer = tmp_path / "outer-index"
    subprocess.run(  # noqa: S603
        [sys.executable, "-c", SCRIPT, str(tmp_path / "repo")],
        cwd=Path(__file__).parent,
        env={**os.environ, "GIT_INDEX_FILE": str(outer)},
        check=True,
    )
    assert not outer.exists()
