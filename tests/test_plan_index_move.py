from pathlib import Path

from tadu.backlog_move import BacklogMove
from tadu.plan_index_move import plan_index_move


def test_the_index_moves_once(tmp_path: Path) -> None:
    old, new = tmp_path / "TODO_HISTORY_INDEX.jsonl", tmp_path / ".tadu" / "history-index.jsonl"
    assert plan_index_move(tmp_path) == BacklogMove()
    old.write_text("{}\n")
    assert plan_index_move(tmp_path) == BacklogMove(renames=((old, new),))
    new.parent.mkdir()
    new.write_text("{}\n")
    assert plan_index_move(tmp_path) == BacklogMove(drops=(old,))
    new.write_text("[]\n")
    conflict = f"{old} and {new} differ; merge them into {new}"
    assert plan_index_move(tmp_path) == BacklogMove(conflicts=(conflict,))
