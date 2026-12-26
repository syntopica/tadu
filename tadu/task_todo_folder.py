"""The todo folder a task file belongs to."""

from __future__ import annotations

from tadu.todo_layout import TODO_DIRS


def task_todo_folder(path: str) -> str:
    """`<backlog>/.tadu`, or `<backlog>/todo`, of a task file path relative to the checkout, above open/ or archive/.

    The nearest folder with either name; a path outside one gives its own folder.
    """
    # strings, not paths: `tadu changes` asks for every file of every commit
    folders = path.split("/")[:-1]
    for depth in range(len(folders), 0, -1):
        # path-name: the todo folder, whichever depth of open/, closed/ or archive/ holds the file
        if folders[depth - 1] in TODO_DIRS:
            return "/".join(folders[:depth])
    return "/".join(folders) or "."
