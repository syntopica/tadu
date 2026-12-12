"""Task commands keep their exact output and file changes: the guard for every later stage."""

import shutil
from collections.abc import Callable
from dataclasses import asdict
from datetime import date
from pathlib import Path

import pytest
from board_states import board_state
from golden_check import golden_check
from golden_clock import golden_clock
from golden_format1_first_id import FORMAT1_FIRST_ID
from golden_format1_repo import format1_repo
from golden_format2_first_id import FORMAT2_FIRST_ID
from golden_format2_repo import format2_repo
from golden_json import golden_json
from golden_masked import masked
from golden_run import run_golden

from tadu.board_payload import board_payload
from tadu.mcp_handle import mcp_handle
from tadu.operation_tools import operation_tools
from tadu.workspace_id import workspace_id

KINDS: dict[str, tuple[Callable[[Path], Path], str]] = {
    "format1": (format1_repo, FORMAT1_FIRST_ID),
    "format2": (format2_repo, FORMAT2_FIRST_ID),
}
COMMANDS: dict[str, list[str]] = {
    "doctor": ["doctor", "."],
    "doctor_json": ["doctor", ".", "--json"],
    "prime": ["prime", "."],
    "list_json": ["list", "--json"],
    "show": ["show", "{id}"],
    "ready": ["ready"],
    "fmt": ["fmt"],
    "fmt_write": ["fmt", "--write"],
    "add": ["add", "--title", "X", "--category", "general", "--type", "untriaged", "--write"],
    "add_markdown": ["add", "--title", "X", "--category", "General", "--write"],
    "close": ["close", "--id", "{id}", "--evidence", "E", "--write"],
    "set": ["set", "{id}", "priority=urgent", "--write"],
}


@pytest.fixture(scope="module")
def templates(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """Each kind of repository, built once per module and copied by every test."""
    return {
        kind: build(tmp_path_factory.mktemp(kind) / "repo") for kind, (build, _) in KINDS.items()
    }


@pytest.fixture
def repo_copy(tmp_path: Path, templates: dict[str, Path]) -> Callable[[str], Path]:
    def copy(kind: str) -> Path:
        return Path(shutil.copytree(templates[kind], tmp_path / "repo"))

    return copy


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("case", COMMANDS)
def test_command_output_and_files_are_frozen(
    kind: str, case: str, repo_copy: Callable[[str], Path], *, update_golden: bool
) -> None:
    repo = repo_copy(kind)
    argv = [word.replace("{id}", KINDS[kind][1]) for word in COMMANDS[case]]
    result = asdict(run_golden(repo, argv))
    result["stdout"], result["stderr"] = (masked(result[k], repo) for k in ("stdout", "stderr"))
    golden_check(f"{kind}__{case}.json", golden_json(result), update=update_golden)


def test_mcp_tools_list_at_write_access_is_frozen(*, update_golden: bool) -> None:
    request = {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
    reply = mcp_handle(request, operation_tools("write"), lambda _name, _args: {})
    golden_check("mcp_tools_list_write.json", golden_json(reply), update=update_golden)


@pytest.mark.parametrize("kind", KINDS)
def test_board_payload_is_frozen(
    kind: str, repo_copy: Callable[[str], Path], *, update_golden: bool
) -> None:
    repo = repo_copy(kind)
    workspace = repo.parent
    (workspace / "tadu-workspace.toml").write_text('version = 1\n[[repository]]\nkey = "repo"\n')
    (workspace / "tadu-workspace.local.toml").write_text(f'version = 1\n[paths]\nrepo = "{repo}"\n')
    with golden_clock():
        payload = board_payload(board_state(workspace, "write"), 14, date(2026, 11, 15))
    text = masked(golden_json(payload), workspace).replace(workspace_id(workspace), "<id>")
    golden_check(f"{kind}__board_payload.json", text, update=update_golden)
