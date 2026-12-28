import os
import stat
from pathlib import Path

from tadu.entry_status import entry_status


def told(status: os.stat_result | None) -> tuple[int, int, int] | None:
    """What tadu reads of a status; Windows leaves the rest out when it lists a folder."""
    return status and (status.st_size, status.st_mtime_ns, stat.S_IFMT(status.st_mode))


def test_the_file_the_link_or_nothing(tmp_path: Path) -> None:
    for name in ("file", "gone"):
        (tmp_path / name).write_text("text")
    (tmp_path / "link").symlink_to("file")
    (tmp_path / "broken").symlink_to("nowhere")
    entries = {entry.name: entry for entry in os.scandir(tmp_path)}
    # as another tadu process moving the file after the folder was listed
    (tmp_path / "gone").unlink()
    assert told(entry_status(entries["file"])) == told((tmp_path / "file").stat())
    assert told(entry_status(entries["link"])) == told((tmp_path / "file").stat())
    assert told(entry_status(entries["broken"])) == told((tmp_path / "broken").lstat())
    assert entry_status(entries["gone"]) is None
