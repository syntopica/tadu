from tadu.fact_required_keys import FACT_REQUIRED_KEYS


def test_keys() -> None:
    assert "value" in FACT_REQUIRED_KEYS
    assert "seal" not in FACT_REQUIRED_KEYS
