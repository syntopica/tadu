from pathlib import Path

from tadu.backlog_move import BacklogMove


def test_plans_add_up() -> None:
    one = BacklogMove(renames=((Path("a"), Path("b")),))
    two = BacklogMove(drops=(Path("c"),), conflicts=("d",))
    assert one + two == BacklogMove(((Path("a"), Path("b")),), (Path("c"),), ("d",))


def test_an_empty_plan_is_false() -> None:
    assert not BacklogMove()
    assert BacklogMove(drops=(Path("c"),))
    assert BacklogMove(conflicts=("d",))
