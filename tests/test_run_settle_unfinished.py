import argparse
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

import tadu.run_settle
from tadu.read_settle_status import read_settle_status
from tadu.save_settle_status import save_settle_status
from tadu.settle_row import SettleRow
from tadu.settle_status import SettleStatus

TODAY = date(2026, 12, 22)


def _args(workspace: Path, *, write: bool = True) -> argparse.Namespace:
    return argparse.Namespace(workspace=str(workspace), write=write, json=False)


def _result(workspace: Path) -> str:
    saved = read_settle_status(workspace)
    assert saved is not None
    return saved.result


def _finished_run(monkeypatch: pytest.MonkeyPatch) -> None:
    """A run over one link that needs a person, without git or a provider."""
    entry = ("mail:a", (), SettleRow("missing", person=True, detail=""))
    fakes = {
        "source_scope": lambda _: (None, None, None, {}),
        "read_source_links": lambda _: ((), ()),
        "invalid_link_sources": lambda _: set(),
        "RemoteReader": lambda *_: None,
        "evaluate_links": lambda *_: [entry],
    }
    for name, fake in fakes.items():
        monkeypatch.setattr(tadu.run_settle, name, fake)


@pytest.mark.parametrize("error", [KeyboardInterrupt(), TypeError("boom")])
def test_an_exception_saves_failed_and_is_raised_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, error: BaseException
) -> None:
    def stop(_: object) -> None:
        raise error

    monkeypatch.setattr(tadu.run_settle, "source_scope", stop)
    good = SettleStatus(datetime.now(UTC), "ran", 1, 0)
    save_settle_status(tmp_path, good)
    with pytest.raises(type(error)):
        tadu.run_settle.run_settle(_args(tmp_path, write=False), TODAY)
    assert read_settle_status(tmp_path) == good
    with pytest.raises(type(error)) as raised:
        tadu.run_settle.run_settle(_args(tmp_path), TODAY)
    assert raised.value is error
    assert _result(tmp_path) == "failed"


def test_a_failed_print_after_a_finished_run_stays_ran(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def closed(*_: object, **__: object) -> None:
        raise BrokenPipeError

    _finished_run(monkeypatch)
    monkeypatch.setattr(tadu.run_settle, "print_settle", closed)
    with pytest.raises(BrokenPipeError):
        tadu.run_settle.run_settle(_args(tmp_path), TODAY)
    assert _result(tmp_path) == "ran"


def test_a_state_directory_that_cannot_be_written_keeps_the_exit_status(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    _finished_run(monkeypatch)
    (tmp_path / "file").write_text("")
    monkeypatch.setenv("TADU_STATE_DIR", str(tmp_path / "file"))
    assert tadu.run_settle.run_settle(_args(tmp_path), TODAY) == 1
    assert "was not saved" in capsys.readouterr().err
