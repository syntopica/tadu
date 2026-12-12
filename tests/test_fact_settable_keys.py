from tadu.fact_settable_keys import FACT_SETTABLE_KEYS


def test_keys() -> None:
    assert "value" in FACT_SETTABLE_KEYS
    assert not {"state", "seal", "sources", "verified_by", "checks"} & FACT_SETTABLE_KEYS
