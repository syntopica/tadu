import json
import sys
from pathlib import Path

import pytest
from team_workspace import team_workspace

from tadu.hide_server_paths import hide_server_paths

JSON = "application/json; charset=utf-8"


QUOTED = pytest.param(
    'say "hi"', marks=pytest.mark.skipif(sys.platform == "win32", reason="no name on Windows")
)


def seen(text: str, workspace: Path) -> str:
    body = json.dumps({"output": text}, ensure_ascii=False).encode()
    status, hidden, content_type = hide_server_paths((200, body, JSON), workspace)
    assert (status, content_type) == (200, JSON)
    return str(json.loads(hidden)["output"])


def test_a_checkout_is_its_key_and_the_workspace_has_no_path(tmp_path: Path) -> None:
    root = team_workspace(tmp_path)
    assert seen(f"{root}/shop/TODO.md:3: J024", root) == "shop/TODO.md:3: J024"
    assert seen(f"in {root}/shop, and {root}.", root) == "in shop, and the workspace."
    assert seen(f"legend\n{root}/shop/TODO.md:1", root) == "legend\nshop/TODO.md:1"
    assert seen(f"{root}/tadu-workspace.toml", root) == "tadu-workspace.toml"


def test_a_path_that_only_starts_the_same_is_another_one(tmp_path: Path) -> None:
    root = team_workspace(tmp_path)
    for other in (f"{root}-old/a", f"/mnt{root}/shop", "/srv/other"):
        assert seen(other, root) == other


@pytest.mark.parametrize("name", [QUOTED, "tienda ñ"])
def test_a_path_inside_printed_json_is_found(tmp_path: Path, name: str) -> None:
    (tmp_path / name).mkdir()
    root = team_workspace(tmp_path / name)
    for ascii_only in (True, False):
        printed = json.dumps({"file": f"{root}/shop/TODO.md"}, ensure_ascii=ascii_only)
        assert json.loads(seen(printed, root)) == {"file": "shop/TODO.md"}


def test_without_a_readable_workspace_its_own_path_still_goes(tmp_path: Path) -> None:
    (tmp_path / "tadu-workspace.toml").write_text("version = ")
    assert seen(f"{tmp_path}/tadu-workspace.toml: bad", tmp_path) == "tadu-workspace.toml: bad"


def test_other_answers_are_as_they_were(tmp_path: Path) -> None:
    page = (200, str(tmp_path).encode(), "text/html; charset=utf-8")
    assert hide_server_paths(page, tmp_path) == page
    root = (200, b'{"a": "/etc"}', JSON)
    assert hide_server_paths(root, Path("/")) == root
