from tadu.fact_key_order import FACT_KEY_ORDER


def test_order_starts_and_ends_as_the_table_does() -> None:
    assert FACT_KEY_ORDER[:3] == ("tadu", "id", "record")
    assert FACT_KEY_ORDER[-2:] == ("closed", "resolution")
    assert len(set(FACT_KEY_ORDER)) == len(FACT_KEY_ORDER)
