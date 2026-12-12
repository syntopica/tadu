import pytest
from sample_verified_fact import FACT_ID

from tadu.fact_reference_problems import fact_reference_problems


def test_clean() -> None:
    assert (
        fact_reference_problems({"id": FACT_ID, "supersedes": FACT_ID, "related": [FACT_ID]}) == ()
    )
    assert fact_reference_problems({}) == ()


@pytest.mark.parametrize("bad", [FACT_ID + "\n", "f-xyz", 5, None])
def test_bad_ids_refused(bad: object) -> None:
    assert fact_reference_problems({"id": bad}) == ("id: must be f- and a lowercase UUID4",)
    assert fact_reference_problems({"supersedes": bad}) == ("supersedes: must be a fact id",)
    assert fact_reference_problems({"related": [FACT_ID, bad]}) == (
        "related[1]: must be a fact id",
    )


def test_related_must_be_a_list() -> None:
    assert fact_reference_problems({"related": FACT_ID}) == ("related: must be a list of fact ids",)
