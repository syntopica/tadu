from sample_verified_fact import FACT_ID, sample_verified_fact

from tadu.fact_line import fact_line


def test_a_verified_fact() -> None:
    assert fact_line(FACT_ID, "current", sample_verified_fact()) == (
        f"{FACT_ID} current housing/home/letter-received "
        'value="2026-03-14" as_of=2026-03-14 verified_by=owner'
    )


def test_a_claimed_fact_has_no_verifier_and_an_attestation_is_marked() -> None:
    fact = sample_verified_fact()
    fact |= {"state": "claimed", "value": None, "sources": [{"kind": "attestation"}, "junk"]}
    assert fact_line(FACT_ID, "claimed", fact) == (
        f"{FACT_ID} claimed housing/home/letter-received value=null as_of=2026-03-14 [attested]"
    )


def test_sources_that_are_not_a_list() -> None:
    fact = sample_verified_fact() | {"sources": 3}
    assert not fact_line(FACT_ID, "current", fact).endswith("[attested]")
