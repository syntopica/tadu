from tadu.is_filled_text import is_filled_text


def test_filled() -> None:
    assert is_filled_text("a")
    assert not is_filled_text("  ")
    assert not is_filled_text(3)
