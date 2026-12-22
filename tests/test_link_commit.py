from pathlib import Path

from git_repo import commit, git
from remote_repo import remote_repo

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.link_commit import link_commit
from tadu.linked_task import LinkedTask
from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text

TASK = LinkedTask(
    "shop",
    "t-22222222-2222-4222-8222-222222222222",
    "urn:uuid:11111111-1111-4111-8111-111111111111",
)
LINK = SourceLink("0b6f.json", "mail:a", "r1", (TASK,), None)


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
