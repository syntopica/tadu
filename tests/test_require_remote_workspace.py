from pathlib import Path

import pytest
from remote_workspace import remote_workspace

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.require_remote_workspace import require_remote_workspace


def test_the_workspace_file_must_be_in_its_folder_on_the_commit(tmp_path: Path) -> None:
    _, clone = remote_workspace(tmp_path, "ops space/")
    require_remote_workspace(fetch_remote_tip(clone / "ops space"))
    said = "the link was not published: tadu-workspace.toml is not on origin/main"
    with pytest.raises(HistoryError, match=said):
        require_remote_workspace(fetch_remote_tip(clone))
