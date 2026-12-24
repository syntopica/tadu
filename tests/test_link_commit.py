from dataclasses import replace
from pathlib import Path

import pytest
from git_repo import commit, git
from partial_clone import partial_clone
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
    # git 2.43 refuses the new entry itself when the folder is a symlink
    said = "would change more than its own file|You have both ops and ops/source-links/"
    with pytest.raises(HistoryError, match=said):
        link_commit(tip, LINK, "chore: link a source")


@pytest.mark.parametrize("left_out", ["blob:none", "tree:0"])
def test_a_partial_clone_makes_and_pushes_the_commit(tmp_path: Path, left_out: str) -> None:
    bare, clone = remote_repo(tmp_path)
    commit(clone, {"docs/deep/a.md": "a\n"}, "Docs")
    git(clone, "push", "-q", "origin", "main")
    tip = fetch_remote_tip(partial_clone(bare, tmp_path / "partial", left_out))
    made = link_commit(tip, LINK, "chore: link a source")
    git(tip.root, "push", "-q", "origin", f"{made}:refs/heads/main")
    assert git(bare, "show", "main:source-links/0b6f.json") == source_link_text(LINK)
    assert git(bare, "show", "main:README.md") == "shop\n"
