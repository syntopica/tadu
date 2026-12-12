from tadu.fact_list_keys import FACT_LIST_KEYS
from tadu.fact_settable_keys import FACT_SETTABLE_KEYS


def test_list_keys_can_be_set() -> None:
    assert FACT_LIST_KEYS <= FACT_SETTABLE_KEYS
