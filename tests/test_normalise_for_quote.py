from tadu.normalise_for_quote import normalise_for_quote


def test_case_whitespace_and_accents() -> None:
    assert normalise_for_quote("  Señal \n\t  FUERTE ") == "señal fuerte"
    assert normalise_for_quote("Señal") == "señal"
