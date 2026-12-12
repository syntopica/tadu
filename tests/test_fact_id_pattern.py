from tadu.fact_id_pattern import FACT_ID_PATTERN


def test_pattern() -> None:
    assert FACT_ID_PATTERN.match("f-3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01")
    assert not FACT_ID_PATTERN.match("3b1e6a52-9c0d-4e7f-8a11-6d2c4b7e9f01")
    assert not FACT_ID_PATTERN.match("f-3B1E6A52-9C0D-4E7F-8A11-6D2C4B7E9F01")
