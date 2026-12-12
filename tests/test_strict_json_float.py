import pytest

from tadu.strict_json_error import StrictJsonError
from tadu.strict_json_float import strict_json_float


def test_refuses() -> None:
    with pytest.raises(StrictJsonError, match=r"float 1[.]5"):
        strict_json_float("1.5")
