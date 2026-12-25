import os
import shutil
import subprocess
from pathlib import Path

import pytest
from git_repo import QUIET, commit, git, git_repo
from write_files import write_files

REPO_ROOT = Path(__file__).resolve().parent.parent
SNIPPET = REPO_ROOT / "docs" / "snippets" / "backlog_only_pre_commit.sh"
# A stand-in for the rest of an existing hook: it only runs when the snippet falls through.
REST_OF_HOOK = "echo full\n"
FAKE_TADU = '#!/bin/sh\necho "doctor $*"\nexit "${DOCTOR_EXIT:-0}"\n'


def run_hook(root: Path, tmp_path: Path, doctor_exit: int = 0) -> subprocess.CompletedProcess[str]:
    """Run the snippet plus REST_OF_HOOK in root, with a fake tadu first on PATH."""
    program = shutil.which("sh")
    if program is None:
        pytest.skip("sh is not installed")
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    fake = bin_dir / "tadu"
    fake.write_text(FAKE_TADU, encoding="utf-8")
    fake.chmod(0o755)
    hook = tmp_path / "pre-commit"
    hook.write_text(SNIPPET.read_text(encoding="utf-8") + REST_OF_HOOK, encoding="utf-8")
    env = {**os.environ, **QUIET, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}"}
    env["DOCTOR_EXIT"] = str(doctor_exit)
    return subprocess.run(  # noqa: S603
        [program, str(hook)], cwd=root, env=env, capture_output=True, text=True, check=False
    )


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    """A repository with one commit holding code and a backlog."""
    root = git_repo(tmp_path / "repo")
    commit(
        root, {"app.py": "x = 1\n", ".tadu/open/t-1.json": "{}\n", "TODO.md": "# TODO\n"}, "base"
    )
    return root


def stage(root: Path, files: dict[str, str]) -> None:
    """Write the files ("" removes one) and stage them, without committing."""
    write_files(root, files)
    if files:
        git(root, "add", "-A", "--", *files)


DOCTOR = "doctor doctor .\n"
FULL = "full\n"


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        ({".tadu/open/t-2.json": "{}\n"}, DOCTOR),
        ({".tadu/open/t-1.json": ""}, DOCTOR),
        ({"TODO.md": "# TODO\n\n- one\n"}, DOCTOR),
        ({"TODO_LOG.md": "# Log\n", "TODO_HISTORY_INDEX.jsonl": "{}\n"}, DOCTOR),
        ({".tadu/open/t-2.json": "{}\n", "app.py": "x = 2\n"}, FULL),
        ({"app.py": "x = 2\n"}, FULL),
        ({"my notes.txt": "a\n"}, FULL),
        ({"todo.md": "lower case is not the backlog\n"}, FULL),
        ({}, FULL),
    ],
    ids=[
        "new task file",
        "deleted task file",
        "format 1 backlog",
        "log and history index",
        "mixed",
        "code only",
        "name with a space",
        "lower-case todo.md",
        "nothing staged",
    ],
)
def test_only_a_backlog_only_commit_runs_doctor_instead_of_the_rest(
    repo: Path, tmp_path: Path, files: dict[str, str], expected: str
) -> None:
    stage(repo, files)
    done = run_hook(repo, tmp_path)
    assert (done.returncode, done.stdout) == (0, expected)


def test_a_rename_out_of_the_backlog_counts_as_a_change_outside_it(
    repo: Path, tmp_path: Path
) -> None:
    git(repo, "mv", ".tadu/open/t-1.json", "notes.json")
    done = run_hook(repo, tmp_path)
    assert done.stdout == FULL


def test_a_failing_doctor_fails_the_hook(repo: Path, tmp_path: Path) -> None:
    stage(repo, {".tadu/open/t-2.json": "{}\n"})
    assert run_hook(repo, tmp_path, doctor_exit=1).returncode == 1


def test_the_docs_show_the_snippet_verbatim() -> None:
    docs = (REPO_ROOT / "docs" / "doctor.md").read_text(encoding="utf-8")
    assert f"```sh\n{SNIPPET.read_text(encoding='utf-8')}```" in docs
