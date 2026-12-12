import pytest
from sample_verified_fact import FACT_ID

from tadu.is_fact_id import is_fact_id


def test_good_id() -> None:
    assert is_fact_id(FACT_ID)


@pytest.mark.parametrize("value", [FACT_ID + "\n", "f-xyz", 5, None, FACT_ID.upper()])
def test_refused(value: object) -> None:
    assert not is_fact_id(value)
