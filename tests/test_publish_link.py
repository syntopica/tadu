import hashlib
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path

import pytest
from add_sample_link import add_sample_link
from git_repo import commit, git
from remote_workspace import remote_workspace
from sample_link import LINK

from tadu.history_error import HistoryError
from tadu.publish_link import publish_link
from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text

OTHER = replace(LINK, name="1c7a.json", source="mail:b")
MESSAGE = "chore: link a source"


def pushed_by_another(bare: Path, directory: Path, link: SourceLink) -> None:
    if not (directory / "other").exists():
        git(directory, "clone", "-q", str(bare), "other")
    other = directory / "other"
    commit(other, {f"ops/source-links/{link.name}": source_link_text(link)}, link.name)
    git(other, "push", "-q", "origin", "main")


def names(bare: Path) -> list[str]:
    return git(bare, "ls-tree", "--name-only", "main:ops/source-links").split()


def head(bare: Path) -> str:
    return git(bare, "rev-parse", "main").strip()


def checkout_state(clone: Path) -> tuple[str, str, str]:
    index = hashlib.sha256((clone / ".git" / "index").read_bytes()).hexdigest()
    return git(clone, "rev-parse", "HEAD"), git(clone, "status", "--porcelain"), index


def test_the_checkout_is_not_touched(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    pushed_by_another(bare, tmp_path, OTHER)
    (clone / "README.md").write_text("changed\n")
    (clone / "staged.md").write_text("staged\n")
    git(clone, "add", "staged.md")
    (clone / ".gitignore").write_text("*\n")
    # a config that pushes tags along must not apply
    git(clone, "tag", "-a", "-m", "mine", "v1")
    git(clone, "config", "push.followTags", "true")
    before = checkout_state(clone)
    assert publish_link(clone / "ops", add_sample_link, MESSAGE) == LINK
    assert checkout_state(clone) == before
    shown = git(bare, "show", "--name-status", "--format=", "main")
    assert shown.split() == ["A", "ops/source-links/0b6f.json"]
    assert git(bare, "tag") == ""


def test_a_rejected_push_is_retried_on_the_new_links(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    seen: list[tuple[SourceLink, ...]] = []

    def edit(links: tuple[SourceLink, ...]) -> SourceLink:
        seen.append(links)
        if len(seen) == 1:
            pushed_by_another(bare, tmp_path, OTHER)
        return LINK

    assert publish_link(clone / "ops", edit, MESSAGE) == LINK
    assert seen == [(), (OTHER,)]
    assert names(bare) == [LINK.name, OTHER.name]


def test_a_second_rejection_changes_nothing(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    calls: list[int] = []

    def edit(_links: tuple[SourceLink, ...]) -> SourceLink:
        calls.append(1)
        pushed_by_another(bare, tmp_path, replace(OTHER, name=f"{len(calls)}.json"))
        return LINK

    with pytest.raises(HistoryError, match="the link was not published") as raised:
        publish_link(clone / "ops", edit, MESSAGE)
    assert str(bare) not in str(raised.value)
    assert len(calls) == 2
    assert names(bare) == ["1.json", "2.json"]


def moved(bare: Path, *ref: str) -> Callable[[tuple[SourceLink, ...]], SourceLink]:
    def edit(_links: tuple[SourceLink, ...]) -> SourceLink:
        git(bare, "update-ref", *ref)
        return LINK

    return edit


def test_a_branch_moved_back_is_not_restored(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    first = head(bare)
    commit(clone, {"later.md": "later\n"}, "Later")
    git(clone, "push", "-q", "origin", "main")
    dropped = head(bare)
    publish_link(clone / "ops", moved(bare, "refs/heads/main", first), MESSAGE)
    assert git(bare, "rev-parse", "main^").strip() == first
    assert dropped not in git(bare, "rev-list", "main").split()


def test_a_deleted_branch_is_not_restored(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    with pytest.raises(HistoryError, match="not known whether"):
        publish_link(clone / "ops", moved(bare, "-d", "refs/heads/main"), MESSAGE)
    assert git(bare, "for-each-ref") == ""


def test_a_hook_that_refuses_is_not_retried(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    hook = clone / ".git" / "hooks" / "pre-push"
    hook.parent.mkdir()
    hook.write_text('#!/bin/sh\necho ran >> "$(git rev-parse --git-dir)/ran"\nexit 1\n')
    hook.chmod(0o755)
    before = head(bare)
    with pytest.raises(HistoryError, match="the link was not published"):
        publish_link(clone / "ops", add_sample_link, MESSAGE)
    assert (clone / ".git" / "ran").read_text() == "ran\n"
    assert head(bare) == before


def test_no_change_makes_no_commit(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    pushed_by_another(bare, tmp_path, LINK)
    before = head(bare)
    assert publish_link(clone / "ops", lambda links: links[0], MESSAGE) == LINK
    assert head(bare) == before


def test_a_retry_starts_from_the_default_branch_of_now(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    git(bare, "branch", "dev", "main")
    calls: list[int] = []

    def edit(_links: tuple[SourceLink, ...]) -> SourceLink:
        if not calls:
            pushed_by_another(bare, tmp_path, OTHER)
            git(bare, "symbolic-ref", "HEAD", "refs/heads/dev")
        calls.append(1)
        return LINK

    assert publish_link(clone / "ops", edit, MESSAGE) == LINK
    assert git(bare, "ls-tree", "--name-only", "dev:ops/source-links") == f"{LINK.name}\n"
    assert names(bare) == [OTHER.name]


def test_a_hook_that_prints_a_lot_does_not_stop_the_push(tmp_path: Path) -> None:
    bare, clone = remote_workspace(tmp_path, "ops/")
    hook = clone / ".git" / "hooks" / "pre-push"
    hook.parent.mkdir()
    hook.write_text("#!/bin/sh\nhead -c 1300000 /dev/zero | tr '\\0' x >&2\n")
    hook.chmod(0o755)
    before = git(bare, "rev-parse", "main")
    publish_link(clone / "ops", lambda _: LINK, MESSAGE)
    assert git(bare, "rev-parse", "main") != before
