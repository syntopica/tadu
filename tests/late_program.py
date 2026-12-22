"""A provider program that never answers in time."""

import pytest

from tadu.program_error import ProgramError


def late_program(monkeypatch: pytest.MonkeyPatch) -> list[object]:
    """Make every provider run time out; the list gets one entry for each run."""
    calls: list[object] = []

    def late(*args: object, **_: object) -> None:
        calls.append(args)
        msg = "no answer"
        raise ProgramError(msg)

    monkeypatch.setattr("tadu.provider_answer.run_program", late)
    return calls
