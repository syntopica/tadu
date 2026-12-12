from tadu.source_check import SourceCheck


def test_fields() -> None:
    check = SourceCheck("h", "found", "", None, "")
    assert (check.hash, check.quote, check.problem_code) == ("h", "found", None)
