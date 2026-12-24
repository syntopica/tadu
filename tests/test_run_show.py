import json
from pathlib import Path

import pytest
from sample_task import sample_id, sample_task
from task_backlog import task_backlog

from tadu.cli import main


def repo(tmp_path: Path, name: str = "shop") -> Path:
    root = tmp_path / name
    root.mkdir()
    (root / "TODO.md").write_text("- [ ] A.\n\n  ID: t-3f2a1b4c-5d6e-4f70-8a91-b2c3d4e5f607\n")
    return root


def first_key(root: Path, capsys: pytest.CaptureFixture[str]) -> str:
    main(["list", str(root), "--json"])
    return str(json.loads(capsys.readouterr().out.splitlines()[0])["key"])


def test_prints_text(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = repo(tmp_path)
    key = first_key(root, capsys)
    assert main(["show", key, str(root)]) == 0
    assert capsys.readouterr().out == "- [ ] A.\n\n  ID: t-3f2a1b4c-5d6e-4f70-8a91-b2c3d4e5f607\n"


def test_json(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = repo(tmp_path)
    key = first_key(root, capsys)
    assert main(["show", key, str(root), "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["key"] == key


def test_unknown_key(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["show", "nope", str(repo(tmp_path))]) == 1
    assert capsys.readouterr().err == "tadu show: nope: no such item\n"


def test_duplicate_keys_show_first(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    one, two = repo(tmp_path, "one"), repo(tmp_path, "two")
    key = first_key(one, capsys)
    assert main(["show", key, str(one), str(two)]) == 0
    captured = capsys.readouterr()
    assert captured.err == f"tadu show: {key} matches 2 items; showing the first\n"
    assert captured.out == "- [ ] A.\n\n  ID: t-3f2a1b4c-5d6e-4f70-8a91-b2c3d4e5f607\n"


def test_problem_and_workspace_error(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["show", "k", str(tmp_path / "gone")]) == 1
    assert "tadu show: gone: " in capsys.readouterr().err
    assert main(["show", "k", "--workspace", str(tmp_path)]) == 2
    assert capsys.readouterr().err.startswith("tadu show: ")


def test_a_task_closed_long_ago_is_found_with_what_points_at_it(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    old = sample_task(1, "done", closed="2020-01-02")
    root = task_backlog(tmp_path, [old, sample_task(2, discovered_from=sample_id(1))])
    assert main(["show", sample_id(1), str(root)]) == 0
    shown = capsys.readouterr().out
    assert '"closed": "2020-01-02"' in shown
    assert "discovered: " in shown


def test_a_logged_item_of_long_ago_is_found(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = repo(tmp_path)
    (root / "TODO_LOG.md").write_text(
        f"# Log\n\n## 2020\n\n### 2020-01\n\n- [x] 2020-01-02 \u2014 **Core:** Old.\n\n"
        f"  ID: {sample_id(1)}\n  - Result: R\n  - Evidence: E\n"
    )
    assert main(["show", sample_id(1), str(root)]) == 0
    assert "Old." in capsys.readouterr().out
