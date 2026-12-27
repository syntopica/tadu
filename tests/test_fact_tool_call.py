import shutil
from pathlib import Path

import pytest
from git_repo import git_repo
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


def host(*roots: Path) -> OperationHost:
    return OperationHost(Scope(tuple(str(r) for r in roots)), "read", main)


@pytest.fixture(scope="module")
def repo(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return fact_only_repo(tmp_path_factory.mktemp("call") / "repo")


def test_the_tools_read_the_scope_whatever_the_working_directory(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    ledger = Path(shutil.copytree(repo, tmp_path / "repo2"))
    (ledger / "facts").rename(ledger / "ledger")
    outside = tmp_path / "outside"
    outside.mkdir()
    monkeypatch.chdir(outside)
    scope = host(ledger)
    shown = fact_tool_call("fact_show", {"id": FACT_ID}, scope)
    assert main(["fact", "show", FACT_ID, f"--dir={ledger.resolve()}"]) == 0
    assert shown["isError"] is False
    assert text(shown) == capsys.readouterr().out.strip()
    listed = fact_tool_call("fact_list", {"current": True, "topic": "housing"}, scope)
    assert FACT_ID in text(listed)
    assert text(fact_tool_call("fact_list", {"topic": "nothing"}, scope)) == "Nothing found."


def test_a_list_joins_checkouts_and_a_show_needs_exactly_one(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    other = Path(shutil.copytree(repo, tmp_path / "other"))
    empty = tmp_path / "empty"
    shutil.copytree(repo, empty)
    shutil.rmtree(empty / "facts" / "closed")
    (empty / "facts" / "closed").mkdir()
    monkeypatch.chdir(tmp_path)
    both = fact_tool_call("fact_list", {}, host(repo, other))
    assert text(both).count(FACT_ID) == 2
    one = fact_tool_call("fact_show", {"id": FACT_ID}, host(repo, empty))
    assert (one["isError"], FACT_ID in text(one)) == (False, True)
    clash = fact_tool_call("fact_show", {"id": FACT_ID}, host(repo, other))
    assert clash["isError"] is True
    assert text(clash).startswith("ambiguous: several checkouts hold it\n")
    none = fact_tool_call("fact_show", {"id": "f-ffffffff"}, host(repo, empty))
    assert none["isError"] is True
    assert str(empty.resolve()) in text(none)


def test_a_checkout_without_a_collection_is_left_out(
    repo: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    plain = git_repo(tmp_path / "plain")
    monkeypatch.chdir(tmp_path)
    scope = host(plain, repo)
    listed = fact_tool_call("fact_list", {}, scope)
    assert (listed["isError"], FACT_ID in text(listed)) == (False, True)
    shown = fact_tool_call("fact_show", {"id": FACT_ID}, scope)
    assert (shown["isError"], FACT_ID in text(shown)) == (False, True)


def test_bad_arguments_and_a_scope_without_a_checkout_are_errors(
    repo: Path, tmp_path: Path
) -> None:
    bad = fact_tool_call("fact_list", {"write": True}, host(repo))
    assert bad == {
        "content": [{"type": "text", "text": "unknown arguments: write"}],
        "isError": True,
    }
    nothing = fact_tool_call("fact_list", {}, host(tmp_path))
    assert (nothing["isError"], text(nothing)) == (True, "no fact collection in scope")


def test_one_repository_of_several(repo: Path, tmp_path: Path) -> None:
    other = Path(shutil.copytree(repo, tmp_path / "other"))
    both = host(repo, other)
    for name in ("other", str(other)):
        shown = fact_tool_call("fact_show", {"id": FACT_ID, "repository": name}, both)
        assert (shown["isError"], FACT_ID in text(shown)) == (False, True)
        assert text(fact_tool_call("fact_list", {"repository": name}, both)).count(FACT_ID) == 1
    unknown = fact_tool_call("fact_list", {"repository": "none"}, both)
    assert unknown["isError"] is True
    assert text(unknown).startswith("no repository none; give --repository as one of: ")
