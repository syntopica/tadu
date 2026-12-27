import io
import sys

import pytest

from tadu.captured_run import captured_run
from tadu.tell_operator import tell_operator


def test_a_line_during_a_captured_call_goes_to_the_operator(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    terminal = io.StringIO()
    monkeypatch.setattr(sys, "__stderr__", terminal)

    def warns(_argv: list[str]) -> int:
        tell_operator("tadu board: /srv/shop is gone")
        return 0

    assert captured_run(warns, ["list"]) == (0, "", "")
    assert terminal.getvalue() == "tadu board: /srv/shop is gone\n"


def test_without_a_terminal_it_goes_to_the_current_standard_error(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(sys, "__stderr__", None)
    tell_operator("gone")
    assert capsys.readouterr().err == "gone\n"
