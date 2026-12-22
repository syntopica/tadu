from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.program_error import ProgramError
from tadu.provider import Provider
from tadu.provider_batch_each import provider_batch_each


def test_only_silence_is_handed_on(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    fake = Provider("mail", tuple(fake_provider(tmp_path, {}, exit_code=1)), ())
    found, silent = provider_batch_each(fake, ("a", "b"))
    assert (set(found), silent) == ({"a", "b"}, None)

    def late(*_: object, **__: object) -> None:
        msg = "no answer"
        raise ProgramError(msg)

    monkeypatch.setattr("tadu.provider_answer.run_program", late)
    assert provider_batch_each(fake, ("a",)) == (
        {"a": "provider mail: no answer"},
        "provider mail: no answer",
    )
