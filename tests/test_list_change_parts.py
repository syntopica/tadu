import pytest

from tadu.list_change_parts import list_change_parts


@pytest.mark.parametrize(
    ("key", "value", "parts"),
    [
        ("labels", "a, b,,", ["a", "b"]),
        ("notes", " One, two.", [" One, two."]),
        ("notes", "", [""]),
        ("links", " https://example.com/?a=1,2 ", ["https://example.com/?a=1,2"]),
        ("files", "a,b.csv", ["a,b.csv"]),
        ("files", "", []),
    ],
)
def test_what_a_value_holds(key: str, value: str, parts: list[str]) -> None:
    assert list_change_parts(key, value) == parts
