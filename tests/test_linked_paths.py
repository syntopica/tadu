from pathlib import Path

from tadu.linked_paths import linked_paths


def test_links_at_any_depth(tmp_path: Path) -> None:
    folder = tmp_path / "todo"
    assert linked_paths(folder) == []
    (folder / "open").mkdir(parents=True)
    assert linked_paths(folder) == []
    (folder / "open" / "t-1.json").symlink_to(tmp_path / "gone")
    assert linked_paths(folder) == [folder / "open" / "t-1.json"]


def test_the_folder_itself(tmp_path: Path) -> None:
    (tmp_path / "todo").symlink_to(tmp_path)
    assert linked_paths(tmp_path / "todo") == [tmp_path / "todo"]
