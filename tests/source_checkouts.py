"""The checkouts a test of the source commands works on."""

import json
from dataclasses import dataclass
from pathlib import Path

from git_repo import git
from task_backlog import task_backlog

from tadu.fetch_remote_tip import fetch_remote_tip
from tadu.read_source_links import read_source_links
from tadu.source_link import SourceLink


@dataclass(frozen=True)
class SourceWorkspace:
    """The workspace clone, the clones of its repositories and the fake provider's folder."""

    root: Path
    repositories: dict[str, Path]
    provider: Path

    def push_task(self, repository: str, *tasks: dict[str, object]) -> None:
        clone = self.repositories[repository]
        config = {"tadu": 2, "categories": {"core": "Core", "sales": "Sales"}}
        task_backlog(clone, list(tasks), config)
        git(clone, "add", "-A")
        git(clone, "commit", "-q", "-m", "Task")
        git(clone, "push", "-q", "origin", "main")

    def open_tasks(self, repository: str) -> list[dict[str, object]]:
        folder = self.repositories[repository] / ".tadu" / "open"
        return [json.loads(path.read_text()) for path in sorted(folder.glob("*.json"))]

    def links(self) -> tuple[SourceLink, ...]:
        """The links the workspace's remote has now."""
        return read_source_links(fetch_remote_tip(self.root))[0]
