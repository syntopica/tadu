import pytest

from tadu.parse_json import MAX_JSON_DEPTH, parse_json


def nested(levels: int) -> str:
    return "[" * levels + "]" * levels


@pytest.mark.parametrize(
    "text", ["1", "{}", '{"a": [1, {"b": null}]}', nested(MAX_JSON_DEPTH), '"' + "[" * 300 + '"']
)
def test_what_is_read(text: str) -> None:
    assert str(parse_json(text)).replace(" ", "")


def test_many_brackets_side_by_side_are_not_deep() -> None:
    assert parse_json("[" + ", ".join(["[]"] * 500) + "]") == [[]] * 500


@pytest.mark.parametrize(
    "text",
    [
        nested(MAX_JSON_DEPTH + 1),
        '{"a":' * 201 + "1" + "}" * 201,
        nested(60_000),
        nested(2_000_000),
    ],
    ids=["list", "object", "deep", "deeper than any decoder"],
)
def test_text_nested_too_deeply_is_a_value_error(text: str) -> None:
    with pytest.raises(ValueError, match=r"^nested deeper than 200 levels$"):
        parse_json(text)


def test_text_that_is_not_json() -> None:
    with pytest.raises(ValueError, match="Expecting value"):
        parse_json("[" * 300 + "x")
