from pathlib import Path

import pytest
from golden_fact_collection import FACT_ID
from golden_fact_only_repo import fact_only_repo

from tadu.cli import main
from tadu.fact_tool_call import fact_tool_call
from tadu.operation_host import OperationHost
from tadu.scope import Scope


def text(result: dict[str, object]) -> str:
    content = result["content"]
    assert isinstance(content, list)
    return str(content[0]["text"])


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fact_only_repo(tmp_path_factory.mktemp("call") / "repo")


def test_show_returns_what_the_command_prints(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.chdir(repo)
    host = OperationHost(Scope(), "read", main)
    result = fact_tool_call("fact_show", {"id": FACT_ID}, host)
    assert main(["fact", "show", FACT_ID]) == 0
    assert result["isError"] is False
    assert text(result) == capsys.readouterr().out.strip()
    listed = fact_tool_call("fact_list", {"current": True, "topic": "housing"}, host)
    assert FACT_ID in text(listed)
    assert text(fact_tool_call("fact_list", {"topic": "nothing"}, host)) == "Nothing found."


def test_a_failing_command_or_bad_arguments_is_an_error(
    repo: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(repo)
    host = OperationHost(Scope(), "read", main)
    missing = fact_tool_call("fact_show", {"id": "f-ffffffff"}, host)
    assert missing["isError"] is True
    bad = fact_tool_call("fact_list", {"write": True}, host)
    assert bad == {
        "content": [{"type": "text", "text": "unknown arguments: write"}],
        "isError": True,
    }
