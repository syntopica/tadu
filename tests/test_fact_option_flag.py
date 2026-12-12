import pytest

from tadu.fact_option_flag import fact_option_flag


@pytest.mark.parametrize(
    ("field", "flag"),
    [("path", "--path"), ("version_date", "--version-date"), ("by", "--attested-by")],
)
def test_flag(field: str, flag: str) -> None:
    assert fact_option_flag(field) == flag
