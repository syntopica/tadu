import pytest

from tadu.strict_json_constant import strict_json_constant
from tadu.strict_json_error import StrictJsonError


def test_refuses() -> None:
    with pytest.raises(StrictJsonError, match="NaN"):
        strict_json_constant("NaN")
