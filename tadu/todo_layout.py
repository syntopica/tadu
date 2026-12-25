"""The names of a task backlog's directory and files."""

from __future__ import annotations

TODO_DIR = ".tadu"
# where tadu 0.2 and earlier kept a task backlog: still read and written until it is moved
LEGACY_TODO_DIR = "todo"
TODO_DIRS = (TODO_DIR, LEGACY_TODO_DIR)
TODO_CONFIG = "tadu.json"
OPEN_DIR = "open"
CLOSED_DIR = "closed"
ARCHIVE_DIR = "archive"
TASK_SUFFIX = ".json"
HISTORY_INDEX = "history-index.jsonl"
# its name beside a TODO.md, and beside the todo/ of tadu 0.2 and earlier
ROOT_HISTORY_INDEX = "TODO_HISTORY_INDEX.jsonl"
