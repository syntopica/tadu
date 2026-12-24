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


def test_only_the_variables_a_run_needs_are_kept() -> None:
    script = "import conftest, os; print(*os.environ)"
    done = subprocess.run(  # noqa: S603
        [sys.executable, "-c", script],
        cwd=Path(__file__).parent,
        env={**os.environ, "INVENTED_TOKEN": "x", "TADU_TODAY": "2026-11-16"},
        check=True,
        capture_output=True,
        text=True,
    )
    kept = done.stdout.split()
    assert {"PATH", "HOME", "TADU_TODAY"} <= set(kept)
    assert "INVENTED_TOKEN" not in kept
