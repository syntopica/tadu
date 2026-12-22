import json
import sys
from pathlib import Path

import pytest
from fake_provider import fake_provider

from tadu.program_error import ProgramError
from tadu.provider import Provider
from tadu.provider_answer import provider_answer
from tadu.provider_error import ProviderError


def program(script: str) -> Provider:
    return Provider("mail", (sys.executable, "-c", script), ())


def test_the_request_and_the_answer(tmp_path: Path) -> None:
    provider = Provider("mail", tuple(fake_provider(tmp_path, {})), ())
    request: dict[str, object] = {"protocol": 1, "operation": "get", "ids": ["a"]}
    assert provider_answer(provider, request) == {
        "protocol": 1,
        "items": [{"id": "a", "state": "missing"}],
    }
    assert json.loads((tmp_path / "requests.jsonl").read_text()) == request


def test_it_runs_in_an_empty_directory_that_is_removed() -> None:
    script = (
        "import os, json; print(json.dumps({'protocol': 1, 'd': os.getcwd(), 'n': os.listdir()}))"
    )
    answer = provider_answer(program(script), {})
    assert answer["n"] == []
    assert not Path(str(answer["d"])).exists()


@pytest.mark.parametrize(
    "answer",
    [
        "",
        "[]",
        "{}",
        '{"protocol": 1.0}',
        '{"protocol": true}',
        '{"protocol": "1"}',
        '{"protocol": 1, "x": "\udcff"}',
        '{"protocol": 1, "x": "\\ud800"}',
        '{"protocol": 1, "x": ' + "[" * 100_000 + "]" * 100_000 + "}",
    ],
    ids=["empty", "list", "none", "float", "bool", "text", "bytes", "surrogate", "deep"],
)
def test_an_answer_that_is_refused(tmp_path: Path, answer: str) -> None:
    provider = Provider("mail", tuple(fake_provider(tmp_path, {}, answer=answer)), ())
    with pytest.raises(ProviderError) as caught:
        provider_answer(provider, {})
    assert not caught.value.silent


def test_a_failed_exit_quotes_standard_error_safely() -> None:
    script = "import sys; sys.stderr.write('bad\\x1b[2J\\n' + 'x' * 900); sys.exit(3)"
    with pytest.raises(ProviderError, match=r"provider mail: exit status 3: bad\[2J x") as caught:
        provider_answer(program(script), {})
    assert len(str(caught.value)) == 300
    assert not caught.value.silent


@pytest.mark.parametrize("flooded", [False, True])
def test_only_a_program_that_gave_nothing_is_silent(
    monkeypatch: pytest.MonkeyPatch, *, flooded: bool
) -> None:
    def run(*_: object, seconds: float) -> None:
        assert seconds == 60
        msg = "no\x1b luck"
        raise ProgramError(msg, flooded=flooded)

    monkeypatch.setattr("tadu.provider_answer.run_program", run)
    with pytest.raises(ProviderError, match="provider mail: no luck") as caught:
        provider_answer(program("pass"), {})
    assert caught.value.silent is not flooded
