from sample_task import sample_id

from tadu.several_match import several_match


def test_each_candidate_is_as_short_as_it_can_be_told_apart() -> None:
    assert several_match([sample_id(1), sample_id(2)], "tasks") == (
        "matches several tasks: t-00000001, t-00000002; give more characters"
    )
