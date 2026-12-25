"""One file nested too deeply to decode is one finding, never the end of the command."""

import json
from pathlib import Path

import pytest
from record_repo import record_repo
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main
from tadu.item_cache_settings import ITEM_CACHE_VERSION
from tadu.read_item_cache import read_item_cache
from tadu.run_codex_hook import run_codex_hook
from tadu.run_hook import run_hook

DEEP = "[" * 2_000_000


@pytest.fixture
def root(tmp_path: Path) -> Path:
    made = task_backlog(tmp_path, [sample_task(1, title="Fix the lamp"), sample_task(2)])
    (made / ".tadu" / "open" / f"{sample_id(2)}.json").write_text(DEEP)
    return made


@pytest.mark.parametrize("command", ["list", "next", "prime", "ready"])
def test_the_other_tasks_are_still_read(
    root: Path, capsys: pytest.CaptureFixture[str], command: str
) -> None:
    assert main([command, str(root)]) == 0
    assert "Fix the lamp" in capsys.readouterr().out


def test_doctor_names_the_task_file(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["doctor", str(root)]) == 1
    expected = f"{sample_id(2)}.json:0: error J001 not JSON (nested deeper than 200 levels)"
    assert expected in capsys.readouterr().out


def test_set_refuses_it(root: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["set", sample_id(2), "priority=high", "--root", str(root), "--write"]) == 2
    assert "nested deeper than 200 levels" in capsys.readouterr().err


def test_doctor_names_the_configuration_and_the_history_index(
    root: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (root / ".tadu" / "tadu.json").write_text(DEEP)
    (root / "TODO_HISTORY_INDEX.jsonl").write_text(f"{DEEP}\n")
    assert main(["doctor", str(root)]) == 1
    out = capsys.readouterr().out
    assert "error C002 not JSON (nested deeper than 200 levels)" in out
    assert "TODO_HISTORY_INDEX.jsonl:1: error H001" in out


def test_doctor_names_a_fact_and_a_finding(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    repo = record_repo(tmp_path)
    for folder in ("open", "findings"):
        (repo / "facts" / folder).mkdir(exist_ok=True)
        (repo / "facts" / folder / "deep.json").write_text(DEEP)
    assert main(["doctor", str(repo)]) == 1
    lines = capsys.readouterr().out.splitlines()
    assert len([line for line in lines if "deep.json" in line and "nested deeper" in line]) == 2


def test_hooks_and_the_cache_ignore_it(tmp_path: Path) -> None:
    assert run_hook(DEEP) is None
    assert run_codex_hook(DEEP) is None
    cache = tmp_path / "cache.json"
    cache.write_text(DEEP)
    assert read_item_cache(cache) == {}
    cache.write_text(json.dumps({"version": ITEM_CACHE_VERSION, "entries": {"a": 1}}))
    assert read_item_cache(cache) == {"a": 1}
