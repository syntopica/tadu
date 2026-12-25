import os
import shutil
import subprocess
from pathlib import Path

import pytest
from git_repo import QUIET, commit, git_repo

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT = REPO_ROOT / "docs" / "snippets" / "classify_backlog_change.sh"
BASE_FILES = {"app.py": "x = 1\n", ".tadu/open/t-1.json": "{}\n", "TODO.md": "# TODO\n"}


def classify(root: Path, tmp_path: Path, base: str) -> str:
    """Run the classifier in root against base and return what it wrote to GITHUB_OUTPUT."""
    program = shutil.which("bash")
    if program is None:
        pytest.skip("bash is not installed")
    output = tmp_path / "github_output"
    output.write_text("", encoding="utf-8")
    env = {**os.environ, **QUIET, "BASE": base, "GITHUB_OUTPUT": str(output)}
    subprocess.run(  # noqa: S603
        [program, "-e", str(SCRIPT)], cwd=root, env=env, capture_output=True, check=True
    )
    return output.read_text(encoding="utf-8")


@pytest.mark.parametrize(
    ("files", "expected"),
    [
        ({".tadu/open/t-2.json": "{}\n"}, "code=false\nbacklog=true\n"),
        ({".tadu/open/t-1.json": ""}, "code=false\nbacklog=true\n"),
        ({"TODO_LOG.md": "# Log\n"}, "code=false\nbacklog=true\n"),
        ({".tadu/open/t-2.json": "{}\n", "app.py": "x = 2\n"}, "code=true\nbacklog=true\n"),
        ({"app.py": "x = 2\n"}, "code=true\nbacklog=false\n"),
    ],
    ids=["new task file", "deleted task file", "format 1 log", "mixed", "code only"],
)
def test_the_classifier_separates_backlog_changes_from_code(
    tmp_path: Path, files: dict[str, str], expected: str
) -> None:
    root = git_repo(tmp_path / "repo")
    base = commit(root, BASE_FILES, "base")
    commit(root, files, "change")
    assert classify(root, tmp_path, base) == expected


@pytest.mark.parametrize(
    "base",
    ["", "0" * 40, "1234567890abcdef1234567890abcdef12345678"],
    ids=["no base", "new branch", "history not fetched"],
)
def test_without_a_usable_base_everything_runs(tmp_path: Path, base: str) -> None:
    root = git_repo(tmp_path / "repo")
    commit(root, BASE_FILES, "base")
    assert classify(root, tmp_path, base) == "code=true\nbacklog=true\n"


def test_the_docs_show_the_classifier_verbatim() -> None:
    docs = (REPO_ROOT / "docs" / "doctor.md").read_text(encoding="utf-8")
    body = SCRIPT.read_text(encoding="utf-8").splitlines(keepends=True)[1:]
    indented = "".join(f"          {line}" if line.strip() else line for line in body)
    assert f"        run: |\n{indented}" in docs
