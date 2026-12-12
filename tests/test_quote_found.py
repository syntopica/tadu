from tadu.quote_found import quote_found


def test_found_across_a_line_break_and_accents() -> None:
    assert quote_found("la señal\nfuerte", "Señal  fuerte")


def test_hyphenated_break_is_not_found() -> None:
    assert not quote_found("exam-\nple", "example")
