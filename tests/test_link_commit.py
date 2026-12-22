from dataclasses import replace
from pathlib import Path

import pytest
from git_repo import commit, git
from remote_repo import remote_repo
from sample_link import LINK

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.history_error import HistoryError
from tadu.link_commit import link_commit
from tadu.source_link_text import source_link_text


def test_one_file_on_top_of_the_fetched_commit_and_nothing_pushed(tmp_path: Path) -> None:
    bare, clone = remote_repo(tmp_path)
    commit(clone, {"ops space/a.md": "a\n"}, "Ops")
    git(clone, "push", "-q", "origin", "main")
    tip = fetch_remote_tip(clone / "ops space")
    # a local replacement must not put its tree under the fetched commit
    other = commit(clone, {"private.md": "mine\n"}, "Local only")
    git(clone, "replace", tip.commit, other)
    made = link_commit(tip, LINK, "chore: link a source")
    path = "ops space/source-links/0b6f.json"
    assert git(clone, "--no-replace-objects", "rev-parse", f"{made}^").strip() == tip.commit
    changed = git(clone, "--no-replace-objects", "diff", "--name-status", tip.commit, made)
    assert changed == f"A\t{path}\n"
    assert git(clone, "show", f"{made}:{path}") == source_link_text(LINK)
    assert git(clone, "log", "-1", "--format=%s", made) == "chore: link a source\n"
    assert git(bare, "rev-parse", "main").strip() == tip.commit


@pytest.mark.parametrize("linked", ["ops", "ops/source-links"])
def test_a_commit_that_would_delete_something_is_refused(tmp_path: Path, linked: str) -> None:
    _, clone = remote_repo(tmp_path)
    (clone / linked).parent.mkdir(exist_ok=True)
    (clone / linked).symlink_to("README.md")
    commit(clone, {}, "Symlink")
    git(clone, "push", "-q", "origin", "main")
    tip = replace(fetch_remote_tip(clone), place="ops/")
    with pytest.raises(HistoryError, match="would change more than its own file"):
        link_commit(tip, LINK, "chore: link a source")
