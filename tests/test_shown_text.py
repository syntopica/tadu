from tadu.shown_text import shown_text


def test_control_characters_and_length() -> None:
    assert shown_text("a\x1b[31mb\nc\u202ed") == "a[31mb cd"
    assert len(shown_text("x" * 900)) == 300
    assert shown_text("  a \x00 \t b ", 3) == "a b"
    assert shown_text("a\udcffb") == "ab"
