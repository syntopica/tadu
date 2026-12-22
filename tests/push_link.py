"""Put a link on the workspace's remote without running `tadu adopt`."""

from git_repo import commit, git
from source_checkouts import SourceWorkspace

from tadu.linked_task import LinkedTask
from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text


def push_link(
    work: SourceWorkspace, name: str, source: str, *tasks: LinkedTask, revision: str = "r1"
) -> None:
    """`source-links/<name>.json`, committed in the workspace clone and pushed."""
    link = SourceLink(f"{name}.json", source, revision, tasks, None)
    commit(work.root, {f"source-links/{link.name}": source_link_text(link)}, "Link")
    git(work.root, "push", "-q", "origin", "main")
