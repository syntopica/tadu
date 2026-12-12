from pathlib import Path

from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.fact_seal_findings import fact_seal_findings

PATH = Path("x.json")


def test_matching_seal_and_claimed_facts_have_none() -> None:
    assert fact_seal_findings(PATH, sealed_fact(A)) == ()
    assert fact_seal_findings(PATH, {"state": "claimed"}) == ()
    assert fact_seal_findings(PATH, {"state": "verified"}) == ()


def test_mismatch_is_v006() -> None:
    found = fact_seal_findings(PATH, {**sealed_fact(A), "title": "Changed"})
    assert [(f.code, f.severity) for f in found] == [("V006", "error")]


def test_unknown_algorithm_is_v010_warning() -> None:
    found = fact_seal_findings(PATH, {**sealed_fact(A), "seal": "blake3:ab"})
    assert [(f.code, f.severity) for f in found] == [("V010", "warning")]
