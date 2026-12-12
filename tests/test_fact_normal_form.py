from tadu.fact_normal_form import fact_normal_form


def test_drops_seal_sorts_and_keeps_unicode() -> None:
    assert fact_normal_form({"b": "é", "a": 1, "seal": "x"}) == '{"a":1,"b":"é"}'.encode()
