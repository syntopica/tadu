from sample_fact_tree import A, B, fact

from tadu.fact_normal_form import fact_normal_form
from tadu.history_offenders import WORKING_TREE, history_offenders
from tadu.verified_version import VerifiedVersion


def test_first_difference_wins_and_working_tree_is_last() -> None:
    a, b = fact(A, subject="a"), fact(B, subject="b")
    first = {
        A: VerifiedVersion(A, "c1", fact_normal_form(a)),
        B: VerifiedVersion(B, "c1", fact_normal_form(b)),
    }
    later = (("c2", A, b"x"), ("c3", A, None), ("c3", B, fact_normal_form(b)))
    assert history_offenders(first, later, {A: a, B: b}) == {A: "c2"}
    assert history_offenders(first, (), {B: {**b, "title": "T"}}) == {
        A: WORKING_TREE,
        B: WORKING_TREE,
    }
    assert history_offenders(first, (), {A: {**a, "seal": "other"}, B: b}) == {}
