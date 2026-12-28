import os
from pathlib import Path

from tadu.entry_status import entry_status


def test_the_file_the_link_or_nothing(tmp_path: Path) -> None:
    for name in ("file", "gone"):
        (tmp_path / name).write_text("text")
    (tmp_path / "link").symlink_to("file")
    (tmp_path / "broken").symlink_to("nowhere")
    entries = {entry.name: entry for entry in os.scandir(tmp_path)}
    # as another tadu process moving the file after the folder was listed
    (tmp_path / "gone").unlink()
    assert entry_status(entries["file"]) == (tmp_path / "file").stat()
    assert entry_status(entries["link"]) == (tmp_path / "file").stat()
    assert entry_status(entries["broken"]) == (tmp_path / "broken").lstat()
    assert entry_status(entries["gone"]) is None
