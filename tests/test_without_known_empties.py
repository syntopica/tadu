"""The writer drops empty keys of the format and keeps everybody else's."""

import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.canonical_task_text import canonical_task_text
from tadu.cli import main

FOREIGN: dict[str, object] = {"zeta": None, "alpha": {}, "x-b": [], "x-a": "", "x-c": 0}


def test_the_order_of_foreign_keys_in_the_file_does_not_change_the_bytes() -> None:
    task = sample_task(1)
    text = canonical_task_text({**FOREIGN, **task, "labels": [], "due": None})
    assert text == canonical_task_text({**task, **dict(reversed(FOREIGN.items()))})
    kept = json.loads(text)
    assert list(kept) == [
        *json.loads(canonical_task_text(task)),
        "alpha",
        "zeta",
        "x-a",
        "x-b",
        "x-c",
    ]
    assert {key: kept[key] for key in FOREIGN} == FOREIGN


def test_fmt_and_set_keep_an_empty_extension_until_it_is_removed(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = task_backlog(tmp_path, [sample_task(1) | {"x-b": [], "x-a": ""}])
    file = root / ".tadu" / "open" / f"{sample_id(1)}.json"
    assert main(["fmt", str(root), "--write"]) == 0
    change = ["set", sample_id(1), "--root", str(root), "--write"]
    assert main([*change, "priority=high"]) == 0
    assert (json.loads(file.read_text())["x-a"], json.loads(file.read_text())["x-b"]) == ("", [])
    capsys.readouterr()
    assert main([*change, "x-b=", "due="]) == 0
    assert capsys.readouterr().out.endswith(": x-b\n")
    assert "x-b" not in json.loads(file.read_text())
