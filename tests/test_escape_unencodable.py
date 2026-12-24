import json

import pytest

from tadu.escape_unencodable import escape_unencodable


@pytest.mark.parametrize(
    ("text", "encoding", "shown"),
    [
        ("Té 日本 €", "cp1252", "Té \\u65e5\\u672c €"),
        ("Té", "ascii", "T\\u00e9"),
        ("\U0001f600", "ascii", "\\ud83d\\ude00"),
        ("Té 日本", "utf-8", "Té 日本"),
        ("half \ud83d", "utf-8", "half \\ud83d"),
        ("half \ud83d", None, "half \ud83d"),
        ("aé" * 5000, "ascii", "a\\u00e9" * 5000),
    ],
    ids=["cp1252", "ascii", "a pair", "utf-8", "half a pair", "in memory", "many"],
)
def test_what_the_encoding_lacks_is_a_json_escape(
    text: str, encoding: str | None, shown: str
) -> None:
    assert escape_unencodable(text, encoding) == shown
    assert json.loads(f'"{escape_unencodable(text, encoding)}"') == text
