from pathlib import Path

import pytest

from tadu.parse_workspace import parse_workspace
from tadu.workspace_error import WorkspaceError


def test_rows_become_entries() -> None:
    data: dict[str, object] = {"version": 1, "repository": [{"key": "shop", "branch": "next"}]}
    workspace = parse_workspace(Path("home"), data)
    assert workspace.root == Path("home")
    assert [(r.key, r.branch) for r in workspace.repositories] == [("shop", "next")]


@pytest.mark.parametrize(
    ("data", "reason"),
    [
        ({}, "version must be 1"),
        ({"version": True}, "version must be 1"),
        ({"version": 1, "extra": 1}, "unknown top-level key extra"),
        ({"version": 1, "repository": [{"key": "a"}, {"key": "a"}]}, "repository key"),
    ],
)
def test_what_is_not_a_workspace(data: dict[str, object], reason: str) -> None:
    with pytest.raises(WorkspaceError, match=reason):
        parse_workspace(Path("home"), data)
