import argparse
import json
from pathlib import Path

import pytest
from git_repo import commit, git_repo
from sample_fact_repo import MANIFEST
from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.run_doctor import run_doctor
from tadu.run_fmt import run_fmt


def fact_repo(root: Path) -> Path:
    shuffled = dict(reversed(list(sealed_fact(A).items())))
    files = {
        "facts/tadu-facts.json": json.dumps(MANIFEST),
        f"facts/closed/{A}.json": json.dumps(shuffled),
    }
    commit(git_repo(root), files, "facts")
    return root


def fmt(root: Path, *, write: bool) -> int:
    return run_fmt(argparse.Namespace(path=str(root), write=write))


def test_fmt_write_rewrites_a_verified_fact_and_leaves_doctor_clean(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = fact_repo(tmp_path)
    seal = json.loads((root / "facts" / "closed" / f"{A}.json").read_text())["seal"]
    run_doctor((str(root),), as_json=False)
    assert "warning V003" in capsys.readouterr().out
    assert fmt(root, write=False) == 0
    assert capsys.readouterr().out == (
        f"facts/closed/{A}.json\ntadu fmt: would rewrite 1 file(s) (dry run: add --write)\n"
    )
    assert fmt(root, write=True) == 0
    assert capsys.readouterr().out.endswith("tadu fmt: rewrote 1 file(s)\n")
    assert json.loads((root / "facts" / "closed" / f"{A}.json").read_text())["seal"] == seal
    assert run_doctor((str(root),), as_json=False) == 0
    assert "V003" not in capsys.readouterr().out


def test_fmt_without_a_backlog_or_facts_still_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert fmt(git_repo(tmp_path), write=False) == 2
    assert "no todo/tadu.json" in capsys.readouterr().err


def test_a_fact_changed_while_fmt_worked_exits_two(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root = fact_repo(tmp_path)
    monkeypatch.setattr("tadu.rewrite_fact_file.backlog_unchanged", lambda *_: False)
    assert fmt(root, write=True) == 2
    assert "changed while tadu worked" in capsys.readouterr().err
