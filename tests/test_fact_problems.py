import pytest
from sample_fact_collection import sample_fact_collection
from sample_verified_fact import FACT_ID, sample_verified_fact

from tadu.fact_problems import fact_problems
from tadu.fact_required_keys import FACT_REQUIRED_KEYS
from tadu.fact_seal import fact_seal


def _problems(fact: dict[str, object]) -> tuple[str, ...]:
    return fact_problems(fact, sample_fact_collection())


def test_the_spec_example_with_a_computed_seal_is_clean() -> None:
    assert _problems(sample_verified_fact()) == ()


@pytest.mark.parametrize("key", FACT_REQUIRED_KEYS)
def test_required_keys(key: str) -> None:
    fact = {k: v for k, v in sample_verified_fact().items() if k != key}
    assert f"{key}: required" in _problems(fact)


def test_id_with_trailing_newline_is_refused() -> None:
    fact = {**sample_verified_fact(), "id": FACT_ID + "\n"}
    assert "id: must be f- and a lowercase UUID4" in _problems(fact)


def test_seal_is_checked_for_shape_not_recomputed() -> None:
    fact = sample_verified_fact()
    fact["title"] = "changed afterwards"
    assert fact["seal"] != fact_seal({k: v for k, v in fact.items() if k != "seal"})
    assert _problems(fact) == ()


def test_each_family_of_problem_is_reported() -> None:
    fact = {**sample_verified_fact(), "verified_by": "agent:x", "topic": "tax", "sources": [{}]}
    got = _problems(fact)
    assert "topic: not declared in the collection" in got
    assert "verified_by: must be a person, never agent:<name>" in got
    assert (
        "sources[0].kind: must be one of document, statute, ruling, url, message, attestation"
        in got
    )


def test_notes_and_links_must_be_lists_of_strings() -> None:
    problems = fact_problems(
        sample_verified_fact() | {"notes": [1], "links": "u"}, sample_fact_collection()
    )
    assert "notes[0]: must be a string" in problems
    assert "links: must be a list of strings" in problems
