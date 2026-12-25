from pathlib import Path

from task_backlog import task_backlog


def legacy_backlog(
    root: Path, tasks: list[dict[str, object]], config: dict[str, object] | None = None
) -> Path:
    """A task backlog in todo/, where tadu 0.2 and earlier kept it; return the repository root."""
    task_backlog(root, tasks, config)
    (root / ".tadu").rename(root / "todo")
    return root
