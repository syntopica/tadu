from tadu.group_rule import group_rule
from tadu.param import Param


def test_a_group_says_how_many_it_takes() -> None:
    params = (
        Param("id", "text", "", exclusive="item", required=True),
        Param("match", "text", "", exclusive="item"),
        Param("open", "flag", "", exclusive="closed"),
        Param("history", "flag", "", exclusive="closed"),
    )
    assert group_rule(params, "item") == "Give exactly one of `id`, `match`."
    assert group_rule(params, "closed") == "Give at most one of `open`, `history`."
