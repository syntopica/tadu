from tadu.read_string_map import read_string_map


def test_map_of_strings() -> None:
    problems: list[str] = []
    assert read_string_map({"a": "A"}, "topics", problems) == {"a": "A"}
    assert problems == []


def test_non_map_and_non_string_values() -> None:
    problems: list[str] = []
    assert read_string_map([], "topics", problems) == {}
    assert read_string_map({"a": 1}, "roots", problems) == {}
    assert problems == ["topics: must be an object", "roots.a: must be a string"]
