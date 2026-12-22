import pytest

from tadu.provider_error import ProviderError
from tadu.split_source import split_source


def test_split_at_the_first_colon() -> None:
    assert split_source("git-hub2:acme/shop:7") == ("git-hub2", "acme/shop:7")
    assert split_source("m:" + "x" * 1000) == ("m", "x" * 1000)


@pytest.mark.parametrize(
    "source",
    [
        "mail",
        "mail:",
        ":a",
        "Mail:a",
        "2m:a",
        "m_x:a",
        "m\n:a",
        "m:a\nb",
        "m:\x7f",
        "m:a\udcff",
        "m:\ud800",
        "m:" + "x" * 1001,
    ],
)
def test_what_is_no_source(source: str) -> None:
    with pytest.raises(ProviderError) as caught:
        split_source(source)
    assert str(caught.value).isprintable()
