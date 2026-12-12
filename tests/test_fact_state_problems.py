import pytest
from sample_verified_fact import sample_verified_fact

from tadu.fact_state_problems import fact_state_problems


def _without(fact: dict[str, object], *keys: str) -> dict[str, object]:
    return {k: v for k, v in fact.items() if k not in keys}


def test_verified_fact_is_clean() -> None:
    assert fact_state_problems(sample_verified_fact()) == ()


def test_claimed_holds_none_of_the_closing_keys() -> None:
    fact = {**sample_verified_fact(), "state": "claimed"}
    assert [p.split(":")[0] for p in fact_state_problems(fact)] == [
        "verified",
        "verified_by",
        "seal",
    ]


def test_claimed_clean() -> None:
    assert fact_state_problems({"state": "claimed"}) == ()


@pytest.mark.parametrize("key", ["sources", "verified", "verified_by", "seal"])
def test_verified_needs(key: str) -> None:
    assert f"{key}: required when verified" in fact_state_problems(
        _without(sample_verified_fact(), key)
    )


def test_agent_verifier_refused() -> None:
    fact = {**sample_verified_fact(), "verified_by": "agent:x"}
    assert fact_state_problems(fact) == ("verified_by: must be a person, never agent:<name>",)
    assert fact_state_problems({**fact, "verified_by": ""}) != ()
    assert fact_state_problems({**fact, "verified_by": 3}) != ()


def test_empty_sources_refused() -> None:
    assert fact_state_problems({**sample_verified_fact(), "sources": []}) == (
        "sources: needs at least one source",
    )


@pytest.mark.parametrize("seal", ["sha256:ABC", "md5:" + "a" * 64, 7])
def test_seal_structure(seal: object) -> None:
    assert fact_state_problems({**sample_verified_fact(), "seal": seal}) == (
        "seal: must be sha256: and 64 lowercase hex digits",
    )


def test_refuted_and_dropped() -> None:
    refuted: dict[str, object] = {
        "state": "refuted",
        "sources": [{}],
        "closed": "2026-12-12",
        "resolution": "wrong",
    }
    assert fact_state_problems(refuted) == ()
    assert fact_state_problems({"state": "refuted"}) == (
        "sources: required when refuted",
        "closed: required when refuted",
        "resolution: required when refuted",
    )
    dropped: dict[str, object] = {"state": "dropped", "closed": "2026-12-12", "resolution": "n/a"}
    assert fact_state_problems(dropped) == ()
    assert fact_state_problems({"state": "dropped"}) == (
        "closed: required when dropped",
        "resolution: required when dropped",
    )


def test_dates_and_resolution_shape() -> None:
    fact: dict[str, object] = {"state": "dropped", "closed": "2026-02-30", "resolution": "a\nb"}
    assert fact_state_problems(fact) == (
        "closed: must be a real day YYYY-MM-DD",
        "resolution: must be one non-empty line",
    )


@pytest.mark.parametrize("by", ["Agent:x", "AGENT:y", " "])
def test_verifier_variants_refused(by: str) -> None:
    assert fact_state_problems({**sample_verified_fact(), "verified_by": by}) == (
        "verified_by: must be a person, never agent:<name>",
    )
