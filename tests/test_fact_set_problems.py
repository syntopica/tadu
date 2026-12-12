import pytest
from sample_verified_fact import sample_verified_fact

from tadu.fact_set_problems import fact_set_problems


def test_title_on_claimed_is_clean() -> None:
    assert fact_set_problems({"state": "claimed"}, {"title": "t", "value": "x"}) == ()


@pytest.mark.parametrize("key", ["state", "seal", "sources", "verified_by", "checks", "id"])
def test_forbidden_keys(key: str) -> None:
    assert fact_set_problems({"state": "claimed"}, {key: 1}) == (f"{key}: cannot be set",)


def test_verified_fact_refuses_value() -> None:
    got = fact_set_problems(sample_verified_fact(), {"value": "2026-01-01"})
    assert got == ("state: only a claimed fact can be set, this one is verified",)
