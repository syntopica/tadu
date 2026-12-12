from pathlib import Path

from golden_format1_log import LOG
from golden_format1_todo import TODO


def format1_repo(tmp: Path) -> Path:
    """A Markdown backlog: open items in three states, a closed log with a legacy entry."""
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "TODO.md").write_text(TODO, encoding="utf-8")
    (tmp / "TODO_LOG.md").write_text(LOG, encoding="utf-8")
    return tmp
