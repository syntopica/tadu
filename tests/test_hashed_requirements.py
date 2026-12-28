"""release/hashed_requirements.sh pins tadu's own files, and stops when one is missing."""

import os
import subprocess
from pathlib import Path

import pytest
from bash_path import BASH

SCRIPT = Path(__file__).parents[1] / "release" / "hashed_requirements.sh"


def run(root: Path) -> subprocess.CompletedProcess[str]:
    """Run it in `root` with a `uv` that answers its two questions and a `sha256sum`."""
    tools = root / "bin"
    tools.mkdir()
    (tools / "uv").write_text('#!/bin/sh\n[ "$1" = version ] && echo 9.8.7 || echo "dep==1"\n')
    (tools / "sha256sum").write_text('#!/bin/sh\n[ -f "$1" ] || exit 1\necho "abc  $1"\n')
    for tool in tools.iterdir():
        tool.chmod(0o755)
    env = {**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    return subprocess.run(  # noqa: S603
        [BASH, str(SCRIPT)], cwd=root, env=env, capture_output=True, text=True, check=False
    )


def test_both_files_are_pinned(tmp_path: Path) -> None:
    (tmp_path / "dist").mkdir()
    for name in ("tadu-9.8.7-py3-none-any.whl", "tadu-9.8.7.tar.gz"):
        (tmp_path / "dist" / name).write_text("x")
    done = run(tmp_path)
    assert done.returncode == 0
    line = " \\\n    --hash=sha256:abc"
    assert done.stdout == f"dep==1\ntadu==9.8.7{line}{line}\n"


@pytest.mark.parametrize("built", [[], ["tadu-9.8.7-py3-none-any.whl"]])
def test_a_missing_file_stops_it(tmp_path: Path, built: list[str]) -> None:
    (tmp_path / "dist").mkdir()
    for name in built:
        (tmp_path / "dist" / name).write_text("x")
    done = run(tmp_path)
    assert done.returncode != 0
    assert "sha256:\n" not in done.stdout
