from pathlib import Path

import pytest
from add_sample_link import add_sample_link
from git_repo import commit, git
from remote_workspace import remote_workspace
from sample_link import LINK

from tadu.history_error import HistoryError
from tadu.publish_link import publish_link
from tadu.source_link import SourceLink


def test_a_workspace_folder_that_became_a_symlink_is_not_replaced(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    git(tmp_path, "clone", "-q", str(bare), "other")
    other = tmp_path / "other"
    (other / "ops").rename(other / "real")
    (other / "ops").symlink_to("real")
    commit(other, {}, "Move")
    git(other, "push", "-q", "origin", "main")
    before = git(bare, "rev-parse", "main")
    with pytest.raises(HistoryError, match="the link was not published"):
        publish_link(clone / "ops", add_sample_link, "chore: link a source")
    assert git(bare, "rev-parse", "main") == before


def test_a_workspace_that_left_before_the_retry_gets_no_link(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    git(tmp_path, "clone", "-q", str(bare), "other")
    other = tmp_path / "other"
    seen: list[tuple[SourceLink, ...]] = []

    def leave(links: tuple[SourceLink, ...]) -> SourceLink:
        commit(other, {"ops/tadu-workspace.toml": ""}, "Remove")
        git(other, "push", "-q", "origin", "main")
        seen.append(links)
        return LINK

    with pytest.raises(HistoryError, match=r"tadu-workspace\.toml is not on origin/main"):
        publish_link(clone / "ops", leave, "chore: link a source")
    assert seen == [()]
    assert git(bare, "log", "-1", "--format=%s", "main") == "Remove\n"
