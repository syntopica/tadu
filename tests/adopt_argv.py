"""The command line of an adoption in a test."""

from source_checkouts import SourceWorkspace


def adopt_argv(
    work: SourceWorkspace, repository: str = "shop", task: str | None = None
) -> list[str]:
    """Adopt `mail:a` into `repository`, as a new task or as `task`."""
    chosen = ["--title", "Prepare the quote"] if task is None else ["--task", task]
    argv = ["adopt", "mail:a", "--workspace", str(work.root), "--repository", repository]
    return [*argv, *chosen]
