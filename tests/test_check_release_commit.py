"""release/check_release_commit.sh lets only a tested commit of main be published."""

import os
import subprocess
from pathlib import Path

import pytest
from bash_path import BASH
from git_repo import QUIET, commit, git, git_repo

SCRIPT = Path(__file__).parents[1] / "release" / "check_release_commit.sh"


@pytest.fixture
def checkout(tmp_path: Path) -> Path:
    """A clone of a repository with one commit on main."""
    origin = git_repo(tmp_path / "origin")
    commit(origin, {"a.txt": "a\n"}, "one")
    git(tmp_path, "clone", "-q", str(origin), "clone")
    return tmp_path / "clone"


def check(checkout: Path, conclusion: str = "success") -> tuple[int, str]:
    """Run it for v1.0.0 with a `gh` that says how the Quality run ended."""
    tools = checkout.parent / "bin"
    tools.mkdir()
    (tools / "gh").write_text(f"#!/bin/sh\necho {conclusion}\n")
    (tools / "gh").chmod(0o755)
    env = {**os.environ, **QUIET, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"}
    done = subprocess.run(  # noqa: S603
        [BASH, str(SCRIPT), "v1.0.0"],
        cwd=checkout,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    return done.returncode, done.stderr


def tag(checkout: Path, *how: str) -> None:
    git(checkout, "tag", *how, "v1.0.0")
    git(checkout, "push", "-q", "origin", "v1.0.0")


def test_a_tested_commit_of_main_may_be_released(checkout: Path) -> None:
    tag(checkout, "-a", "-m", "tadu 1.0.0")
    assert check(checkout) == (0, "")


def test_a_lightweight_tag_is_refused(checkout: Path) -> None:
    tag(checkout)
    assert check(checkout) == (1, "v1.0.0 is not an annotated tag\n")


def test_another_commit_than_the_tagged_one_is_refused(checkout: Path) -> None:
    tag(checkout, "-a", "-m", "tadu 1.0.0")
    commit(checkout, {"a.txt": "b\n"}, "two")
    assert check(checkout) == (1, "v1.0.0 is not the commit checked out here\n")


def test_a_commit_outside_main_is_refused(checkout: Path) -> None:
    commit(checkout, {"a.txt": "b\n"}, "two")
    tag(checkout, "-a", "-m", "tadu 1.0.0")
    assert check(checkout) == (1, "v1.0.0 is not on main\n")


@pytest.mark.parametrize(("conclusion", "said"), [("failure", "failure"), ("", "no run")])
def test_a_commit_that_has_not_passed_is_refused(
    checkout: Path, conclusion: str, said: str
) -> None:
    tag(checkout, "-a", "-m", "tadu 1.0.0")
    code, error = check(checkout, conclusion)
    assert code == 1
    assert error.startswith("the Quality workflow has not passed on ")
    assert error.endswith(f": {said}\n")
