import pytest

from tadu.parse_file_json import parse_file_json


@pytest.mark.parametrize(
    ("text", "value"),
    [
        ('{"a": 1.5, "b": {"a": null}}', {"a": 1.5, "b": {"a": None}}),
        (r'"\ud83d\ude00"', "\U0001f600"),
        (r'"\\ud800"', r"\ud800"),
    ],
)
def test_what_is_read(text: str, value: object) -> None:
    assert parse_file_json(text) == value


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", "Expecting property name"),
        ('{"notes": ["a"], "notes": ["b"]}', "duplicate key 'notes'"),
        ('{"x-team": {"a": 1, "a": 2}}', "duplicate key 'a'"),
        (r'{"title": "\uD800 b"}', "half of a surrogate pair"),
        (r'{"\udfff": 1}', "half of a surrogate pair"),
        ('{"x-ratio": 0.12345678901234567890123}', "would be written as 0.12345678901234568"),
        ('{"x-ratio": 1e999}', "would be written as inf"),
        ('{"x-ratio": NaN}', "NaN is not allowed"),
        ('{"x-ratio": -Infinity}', "-Infinity is not allowed"),
    ],
)
def test_what_a_rewrite_could_not_keep(text: str, reason: str) -> None:
    with pytest.raises(ValueError, match=reason):
        parse_file_json(text)
