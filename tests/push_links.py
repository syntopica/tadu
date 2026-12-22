"""Put several one-task links on the workspace's remote with one push."""

from git_repo import commit, git
from source_checkouts import SourceWorkspace

from tadu.linked_task import LinkedTask
from tadu.source_link import SourceLink
from tadu.source_link_text import source_link_text


def push_links(work: SourceWorkspace, links: dict[str, tuple[str, LinkedTask]]) -> None:
    """`source-links/<name>.json` for each name, with its source and task, revision `r1`."""
    files: dict[str, str] = {}
    for name, (source, task) in links.items():
        link = SourceLink(f"{name}.json", source, "r1", (task,), None)
        files[f"source-links/{link.name}"] = source_link_text(link)
    commit(work.root, files, "Links")
    git(work.root, "push", "-q", "origin", "main")
