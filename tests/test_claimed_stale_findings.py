from datetime import date
from pathlib import Path

from claimed_fact import claimed_fact
from sample_fact_collection import sample_fact_collection
from sample_fact_tree import A
from sealed_fact import sealed_fact

from tadu.claimed_stale_findings import claimed_stale_findings

COLLECTION = sample_fact_collection()
PATH = Path("x.json")


def test_flips_the_day_after_the_limit() -> None:
    item = claimed_fact(A, created="2026-12-01")
    assert claimed_stale_findings(PATH, item, COLLECTION, date(2026, 12, 15)) == ()
    found = claimed_stale_findings(PATH, item, COLLECTION, date(2026, 12, 16))
    assert [(f.code, f.severity) for f in found] == [("V014", "warning")]


def test_other_states_are_never_stale() -> None:
    assert claimed_stale_findings(PATH, sealed_fact(A), COLLECTION, date(2030, 1, 1)) == ()
