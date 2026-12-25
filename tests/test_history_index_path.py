from pathlib import Path

from tadu.history_index_path import history_index_path


def test_the_new_place_first(tmp_path: Path) -> None:
    root_index = tmp_path / "TODO_HISTORY_INDEX.jsonl"
    assert history_index_path(tmp_path) == root_index
    index = tmp_path / ".tadu" / "history-index.jsonl"
    index.parent.mkdir()
    index.write_text("")
    assert history_index_path(tmp_path) == index
