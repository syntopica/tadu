from pathlib import Path

from tadu.backlog_move import BacklogMove
from tadu.moved_files import moved_files


def test_a_folder_and_a_file(tmp_path: Path) -> None:
    (tmp_path / "todo" / "open").mkdir(parents=True)
    (tmp_path / "todo" / "open" / "t-1.json").write_text("{}")
    (tmp_path / "index").write_text("")
    plan = BacklogMove(
        renames=(
            (tmp_path / "todo", tmp_path / ".tadu"),
            (tmp_path / "index", tmp_path / ".tadu" / "index"),
        )
    )
    assert moved_files(plan) == [
        (tmp_path / "todo" / "open" / "t-1.json", tmp_path / ".tadu" / "open" / "t-1.json"),
        (tmp_path / "index", tmp_path / ".tadu" / "index"),
    ]
