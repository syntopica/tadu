import json
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST

from tadu.task_checks_apply import task_checks_apply

FACTS = {"facts/tadu-facts.json": json.dumps(MANIFEST)}


@pytest.fixture(scope="module")
def repos(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    made = {}
    for name, files in {
        "facts": FACTS,
        "plain": {"a.txt": "a"},
        "markdown": {**FACTS, "TODO.md": "# TODO\n"},
        "log": {**FACTS, "TODO_LOG.md": "# Log\n"},
        "tasks": {**FACTS, ".tadu/tadu.json": "{}"},
    }.items():
        made[name] = git_repo(tmp_path_factory.mktemp(name))
        commit(made[name], files, "x")
    return made


def test_false_only_for_a_fact_checkout_with_no_backlog_file(repos: dict[str, Path]) -> None:
    assert {n: task_checks_apply(p) for n, p in repos.items()} == {
        "facts": False,
        "plain": True,
        "markdown": True,
        "log": True,
        "tasks": True,
    }


def test_outside_git_and_missing_roots_keep_the_task_checks(tmp_path: Path) -> None:
    assert task_checks_apply(tmp_path)
    assert task_checks_apply(tmp_path / "gone")
