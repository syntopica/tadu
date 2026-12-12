from dataclasses import replace
from pathlib import Path

from sample_fact_collection import sample_fact_collection

from tadu.fact_collection import FactCollection
from tadu.read_fact_files import read_fact_files


def collection(tmp_path: Path) -> FactCollection:
    return replace(sample_fact_collection(), directory=tmp_path)


def test_reads_both_folders_sorted_without_recursion(tmp_path: Path) -> None:
    (tmp_path / "open").mkdir()
    (tmp_path / "closed").mkdir()
    (tmp_path / "open" / "b.json").write_text('{"a": 1}')
    (tmp_path / "open" / "a.json").write_text('{"a": 2}')
    (tmp_path / "closed" / "c.json").write_text('{"a": 3}')
    (tmp_path / "open" / "notes.txt").write_text("x")
    (tmp_path / "open" / "sub").mkdir()
    (tmp_path / "open" / "sub" / "d.json").write_text("{}")
    files = read_fact_files(collection(tmp_path))
    assert [(f.path.name, f.folder, f.data) for f in files] == [
        ("a.json", "open", {"a": 2}),
        ("b.json", "open", {"a": 1}),
        ("c.json", "closed", {"a": 3}),
    ]


def test_bad_files_give_a_problem(tmp_path: Path) -> None:
    (tmp_path / "open").mkdir()
    (tmp_path / "open" / "a.json").write_text('{"a": 1, "a": 2}')
    (tmp_path / "open" / "b.json").write_text("[1]")
    (tmp_path / "open" / "c.json").write_text("{")
    (tmp_path / "open" / "d.json").write_bytes(b"\xff")
    (tmp_path / "open" / "e.json").mkdir()
    files = read_fact_files(collection(tmp_path))
    assert all(f.data is None and f.problem for f in files)
    assert len(files) == 5


def test_missing_folders(tmp_path: Path) -> None:
    assert read_fact_files(collection(tmp_path)) == ()
