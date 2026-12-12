from typing import cast

from sample_verified_fact import sample_verified_fact

from tadu.fact_sources_problems import fact_sources_problems


def test_clean() -> None:
    assert fact_sources_problems(sample_verified_fact()) == ()
    assert fact_sources_problems({}) == ()


def test_prefixes_the_index() -> None:
    source: dict[str, object] = {"kind": "url", "url": "u", "retrieved": "2026-01-01"}
    assert fact_sources_problems({"sources": [source]}) == ("sources[0].quote: required",)


def test_shapes() -> None:
    assert fact_sources_problems({"sources": "x"}) == ("sources: must be a list",)
    assert fact_sources_problems({"sources": [3]}) == ("sources[0]: must be an object",)


def test_verified_document_needs_checks() -> None:
    fact = sample_verified_fact()
    sources = cast("list[dict[str, object]]", fact["sources"])
    fact["sources"] = [{k: v for k, v in sources[0].items() if k != "checks"}]
    assert fact_sources_problems(fact) == ("sources[0].checks: required on a verified document",)
    assert fact_sources_problems({**fact, "state": "claimed"}) == ()
