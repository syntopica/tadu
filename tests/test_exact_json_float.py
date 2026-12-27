import pytest

from tadu.exact_json_float import exact_json_float


@pytest.mark.parametrize("text", ["0.1", "1.50", "-2.5e3", "1e-7", "0.0"])
def test_a_number_a_float_holds_is_read(text: str) -> None:
    assert exact_json_float(text) == float(text)


@pytest.mark.parametrize("text", ["0.1000000000000000000001", "1e999", "1e-999"])
def test_a_number_a_float_would_change_is_refused(text: str) -> None:
    with pytest.raises(ValueError, match="keep it as text"):
        exact_json_float(text)
