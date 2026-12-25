"""A close never records a blank proof, and a stored blank proof is no proof."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


@pytest.mark.parametrize("blank", ["", "   "])
@pytest.mark.parametrize(
    "options",
    [("--evidence",), ("--resolution",), ("--duplicate-of",), ("--evidence", "ok", "--result")],
)
def test_a_blank_option_is_refused_and_writes_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], options: tuple[str, ...], blank: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1)])
    before = {p: p.read_text() for p in (root / ".tadu").rglob("*.json")}
    assert main(["close", str(root), "--id", sample_id(1), *options, blank, "--write"]) == 2
    assert f"{options[-1]} must not be blank" in capsys.readouterr().err
    assert {p: p.read_text() for p in (root / ".tadu").rglob("*.json")} == before


@pytest.mark.parametrize("line", ["", "  "])
def test_doctor_refuses_a_done_task_with_blank_evidence(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], line: str
) -> None:
    root = task_backlog(tmp_path, [sample_task(1, "done")])
    path = root / ".tadu" / "closed" / f"{sample_id(1)}.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "evidence": [line]}, indent=2))
    assert main(["doctor", str(root)]) == 1
    assert "J003 evidence must have a line that is not blank" in capsys.readouterr().out
