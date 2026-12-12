from tadu.fact_float_paths import fact_float_paths


def test_every_float_with_its_path() -> None:
    fact = {"a": 1.5, "b": [1, {"c": 2.0}], "d": "1.5", "e": True}
    assert fact_float_paths(fact) == ("a", "b[1].c")
    assert fact_float_paths(1.5) == ("value",)
    assert fact_float_paths({"x": [1, "y", None]}) == ()
