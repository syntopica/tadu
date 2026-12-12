from sample_fact_tree import A, fact

from tadu.claimed_fact_form import claimed_fact_form


def test_a_closed_fact_has_the_form_of_its_claimed_self() -> None:
    claimed = {
        k: v
        for k, v in fact(A, state="claimed").items()
        if k not in ("verified_by", "seal", "verified")
    }
    assert claimed_fact_form(fact(A)) == claimed_fact_form(claimed)
    assert claimed_fact_form(fact(A)) != claimed_fact_form({**claimed, "title": "x"})
