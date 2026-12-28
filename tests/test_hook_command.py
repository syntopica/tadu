import io
import json
from pathlib import Path

import pytest

from tadu.cli import main
from tadu.hook_command import hook_command


def stdin(monkeypatch: pytest.MonkeyPatch, data: bytes) -> None:
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(data), encoding="utf-8"))


def test_prints_only_when_there_is_something_to_say(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    stdin(monkeypatch, b"{}")
    assert hook_command() == 0
    assert capsys.readouterr().out == ""
    (tmp_path / "TODO.md").write_text("- [x] stray\n")
    edited = {"file_path": str(tmp_path / "TODO.md")}
    payload = json.dumps({"tool_name": "Edit", "tool_input": edited})
    stdin(monkeypatch, payload.encode())
    assert hook_command() == 0
    assert "T003" in capsys.readouterr().out


def test_undecodable_input_is_silent(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    stdin(monkeypatch, b"\xff")
    assert hook_command() == 0
    assert capsys.readouterr().out == ""


def test_cli_dispatches_the_codex_adapter(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    (tmp_path / "TODO.md").write_text("# TODO\n\n- [ ] Fix login\n")
    payload = json.dumps({"cwd": str(tmp_path), "prompt": "revisa las tareas pendientes"})
    stdin(monkeypatch, payload.encode())
    assert main(["hook", "codex"]) == 0
    assert "Open: 1 item." in capsys.readouterr().out
