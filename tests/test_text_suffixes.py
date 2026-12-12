from tadu.text_suffixes import TEXT_SUFFIXES


def test_suffixes() -> None:
    assert ".txt" in TEXT_SUFFIXES
    assert ".pdf" not in TEXT_SUFFIXES
