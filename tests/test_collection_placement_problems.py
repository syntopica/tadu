from pathlib import Path

from tadu.collection_placement_problems import collection_placement_problems

NAME = "tadu-facts.json"


def _manifest(top: Path, rel: str) -> Path:
    path = top / rel / NAME
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{}")
    return path


def test_clean_layout_has_no_problems(tmp_path: Path) -> None:
    a = _manifest(tmp_path, "facts")
    b = _manifest(tmp_path, "other/facts")
    assert collection_placement_problems(tmp_path, (a, b)) == ()


def test_inside_todo_is_a_problem(tmp_path: Path) -> None:
    m = _manifest(tmp_path, ".tadu/facts")
    assert collection_placement_problems(tmp_path, (m,)) == ((m, "inside .tadu/"),)


def test_inside_another_collection_is_a_problem(tmp_path: Path) -> None:
    outer = _manifest(tmp_path, "a")
    inner = _manifest(tmp_path, "a/b")
    assert collection_placement_problems(tmp_path, (outer, inner)) == (
        (inner, "inside the collection at a"),
    )


def test_contains_task_backlog_is_a_problem(tmp_path: Path) -> None:
    m = _manifest(tmp_path, "a")
    (tmp_path / "a/sub/.tadu").mkdir(parents=True)
    (tmp_path / "a/sub/.tadu/tadu.json").write_text("{}")
    (tmp_path / "a/TODO.md").write_text("")
    assert collection_placement_problems(tmp_path, (m,)) == (
        (m, "contains a task backlog at a/TODO.md"),
        (m, "contains a task backlog at a/sub/.tadu/tadu.json"),
    )


def test_problems_sorted_by_manifest_path(tmp_path: Path) -> None:
    z = _manifest(tmp_path, "z/.tadu")
    a = _manifest(tmp_path, "a/.tadu")
    got = collection_placement_problems(tmp_path, (z, a))
    assert [p for p, _ in got] == [a, z]
