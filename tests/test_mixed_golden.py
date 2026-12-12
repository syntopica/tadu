"""Task commands on a repository that also holds facts match the format 2 goldens."""

import json
import shutil
from collections.abc import Callable
from dataclasses import asdict
from pathlib import Path

import pytest
from git_repo import git_repo
from golden_commands import COMMANDS
from golden_dir import GOLDEN
from golden_fact_only_repo import fact_only_repo
from golden_format2_first_id import FORMAT2_FIRST_ID
from golden_json import golden_json  # noqa: F401
from golden_masked import masked
from golden_mixed_repo import mixed_repo
from golden_run import run_golden


@pytest.fixture(scope="module")
def templates(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    return {
        "mixed": mixed_repo(tmp_path_factory.mktemp("mixed") / "repo"),
        "fact_only": fact_only_repo(tmp_path_factory.mktemp("fact_only") / "repo"),
    }


@pytest.fixture
def mixed_copy(tmp_path: Path, templates: dict[str, Path]) -> Callable[[], Path]:
    return lambda: Path(shutil.copytree(templates["mixed"], tmp_path / "repo"))


def without_facts(text: str) -> str:
    kept = (
        line
        for line in text.splitlines(keepends=True)
        if "facts/" not in line and not line.startswith("Facts ")
    )
    return "".join(kept)


@pytest.mark.parametrize("case", COMMANDS)
def test_mixed_repo_matches_the_format2_golden(case: str, mixed_copy: Callable[[], Path]) -> None:
    repo = mixed_copy()
    argv = [word.replace("{id}", FORMAT2_FIRST_ID) for word in COMMANDS[case]]
    result = asdict(run_golden(repo, argv))
    golden = json.loads((GOLDEN / f"format2__{case}.json").read_text(encoding="utf-8"))
    assert result["exit"] == golden["exit"]
    assert without_facts(masked(result["stdout"], repo)) == golden["stdout"]
    if case == "prime":
        assert result["stdout"].count("\nFacts ") == 1
    assert masked(result["stderr"], repo) == golden["stderr"]
    tree = {k: v for k, v in result["tree"].items() if not k.startswith("facts/")}
    assert tree == golden["tree"]


def test_fact_only_repo_doctor_has_no_task_findings(
    templates: dict[str, Path], tmp_path: Path
) -> None:
    repo = Path(shutil.copytree(templates["fact_only"], tmp_path / "repo"))
    result = run_golden(repo, ["doctor", "."])
    assert (result.exit, result.stdout, result.stderr) == (0, "", "")
    assert "T001" not in result.stdout


def test_a_repository_with_neither_keeps_its_t001_golden(tmp_path: Path) -> None:
    git_repo(tmp_path / "git")
    for root in (tmp_path, tmp_path / "git"):
        result = run_golden(root, ["doctor", "."])
        assert result.exit == 1
        assert "T001" in result.stdout
