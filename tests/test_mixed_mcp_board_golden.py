"""On a repository with facts the board payload and the MCP listing keep their task goldens."""

import io
import json
from pathlib import Path

import pytest
from golden_board_text import golden_board_text
from golden_dir import GOLDEN
from golden_format2_repo import format2_repo
from golden_mixed_repo import mixed_repo

from tadu.cli import main

LISTING = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}


def tools(
    repo: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> list[dict[str, object]]:
    monkeypatch.chdir(repo)
    data = (json.dumps(LISTING) + "\n").encode()
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(data), encoding="utf-8"))
    assert main(["mcp", ".", "--allow", "write"]) == 0
    listed: list[dict[str, object]] = json.loads(capsys.readouterr().out)["result"]["tools"]
    return listed


def test_the_listing_without_facts_is_the_golden_and_with_facts_adds_two(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    golden = json.loads((GOLDEN / "mcp_tools_list_write.json").read_text(encoding="utf-8"))
    plain = tools(format2_repo(tmp_path / "plain"), monkeypatch, capsys)
    assert plain == golden["result"]["tools"]
    with_facts = tools(mixed_repo(tmp_path / "mixed"), monkeypatch, capsys)
    assert [t["name"] for t in with_facts[len(plain) :]] == ["fact_list", "fact_show"]
    assert with_facts[: len(plain)] == plain


def test_the_board_payload_of_a_mixed_repository_is_the_format2_golden(tmp_path: Path) -> None:
    workspace = tmp_path / "ws"
    repo = mixed_repo(workspace / "repo")
    (workspace / "tadu-workspace.toml").write_text('version = 1\n[[repository]]\nkey = "repo"\n')
    (workspace / "tadu-workspace.local.toml").write_text(f'version = 1\n[paths]\nrepo = "{repo}"\n')
    assert golden_board_text(workspace) == (GOLDEN / "format2__board_payload.json").read_text(
        encoding="utf-8"
    )
