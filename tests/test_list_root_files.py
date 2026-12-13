from pathlib import Path

from tadu.list_root_files import list_root_files


def test_lists_matching_files_from_the_fixed_folders(tmp_path: Path) -> None:
    root = tmp_path / "root"
    for name in ("top.md", "a/one.md", "a/b/two.md", "a/b/skip.txt", "c/three.md"):
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("x")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "far.md").write_text("x")
    (root / "a" / "linked").symlink_to(outside)
    (root / "a" / "alias.md").symlink_to(outside / "far.md")
    assert list_root_files(root, "a/**/*.md") == ("a/alias.md", "a/b/two.md", "a/one.md")
    assert list_root_files(root, "**/*.md") == (
        "a/alias.md",
        "a/b/two.md",
        "a/one.md",
        "c/three.md",
        "top.md",
    )
    assert list_root_files(root, "*.md") == ("top.md",)
    assert list_root_files(root, "a/b/two.md") == ("a/b/two.md",)


def test_a_missing_root_or_folder_lists_nothing(tmp_path: Path) -> None:
    assert list_root_files(tmp_path / "gone", "**/*.md") == ()
    assert list_root_files(tmp_path, "gone/**/*.md") == ()
