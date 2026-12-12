from tadu.fact_write_error import FactWriteError


def test_problems() -> None:
    error = FactWriteError(("a: x", "b: y"))
    assert error.problems == ("a: x", "b: y")
    assert str(error) == "a: x; b: y"
