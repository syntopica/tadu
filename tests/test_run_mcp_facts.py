import io
import json
from pathlib import Path

import pytest
from git_repo import git_repo
from golden_fact_collection import FACT_ID
from golden_fact_only_repo import fact_only_repo

from tadu.cli import main

LISTING = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
SHOW = {
    "jsonrpc": "2.0",
    "id": 2,
    "method": "tools/call",
    "params": {"name": "fact_show", "arguments": {"id": FACT_ID}},
}


def serve(
    repo: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    *messages: dict[str, object],
) -> list[dict[str, object]]:
    monkeypatch.chdir(repo)
    data = "".join(json.dumps(m) + "\n" for m in messages).encode()
    monkeypatch.setattr("sys.stdin", io.TextIOWrapper(io.BytesIO(data), encoding="utf-8"))
    assert main(["mcp", "."]) == 0
    return [json.loads(line) for line in capsys.readouterr().out.splitlines()]


def test_the_fact_tools_appear_only_with_a_collection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    with_facts = fact_only_repo(tmp_path / "with")
    without = git_repo(tmp_path / "without")
    plain = serve(without, monkeypatch, capsys, LISTING)
    (listing, shown) = serve(with_facts, monkeypatch, capsys, LISTING, SHOW)
    plain_names = [t["name"] for t in plain[0]["result"]["tools"]]  # type: ignore[index]
    names = [t["name"] for t in listing["result"]["tools"]]  # type: ignore[index]
    assert names == [*plain_names, "fact_list", "fact_show"]
    assert main(["fact", "show", FACT_ID]) == 0
    assert shown["result"]["content"][0]["text"] == capsys.readouterr().out.strip()  # type: ignore[index]
