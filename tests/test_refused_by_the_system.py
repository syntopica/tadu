"""A file or folder the system refuses ends a command with its path, not a traceback."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from needs_permission_bits import needs_permission_bits
from task_backlog import task_backlog

from tadu.cli import main
from tadu.signed_in_login import SIGNED_IN_LOGIN

pytestmark = needs_permission_bits

CREATE = ["--title", "Ship", "--category", "general", "--type", "task", "--write"]


@pytest.fixture
def closed(tmp_path: Path) -> Iterator[Path]:
    root = task_backlog(tmp_path / "shop", [])
    folder = root / ".tadu" / "open"
    folder.mkdir(exist_ok=True)
    folder.chmod(0o555)
    yield root
    folder.chmod(0o755)


def test_the_path_is_named(closed: Path, capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["add", str(closed), *CREATE]) == 2
    err = capsys.readouterr().err
    assert err.startswith("tadu: [Errno 13] Permission denied: ")
    assert ".tadu/open" in err


def test_a_team_board_keeps_the_path_to_itself(closed: Path) -> None:
    token = SIGNED_IN_LOGIN.set("ana")
    try:
        with pytest.raises(PermissionError):
            main(["add", str(closed), *CREATE])
    finally:
        SIGNED_IN_LOGIN.reset(token)
